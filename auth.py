import bcrypt
import jwt
from datetime import datetime, timedelta
from functools import wraps
from flask import request, jsonify, current_app

# ─── Password Hashing ────────────────────────────────────────────────────────

def hash_password(plain_password: str) -> str:
    """Hash a plain-text password using bcrypt (auto-salted)."""
    salt = bcrypt.gensalt(rounds=12)          # cost factor 12
    hashed = bcrypt.hashpw(plain_password.encode('utf-8'), salt)
    return hashed.decode('utf-8')

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a plain-text password against a bcrypt hash."""
    return bcrypt.checkpw(
        plain_password.encode('utf-8'),
        hashed_password.encode('utf-8')
    )

# ─── JWT Token Management ────────────────────────────────────────────────────

ACCESS_TOKEN_EXPIRY  = timedelta(minutes=15)   # short-lived
REFRESH_TOKEN_EXPIRY = timedelta(days=7)        # long-lived

def generate_tokens(user_id: int, username: str) -> tuple[str, str]:
    """Generate a (access_token, refresh_token) pair."""
    secret = current_app.config['SECRET_KEY']
    now    = datetime.utcnow()

    access_payload = {
        'sub':      user_id,
        'username': username,
        'type':     'access',
        'iat':      now,
        'exp':      now + ACCESS_TOKEN_EXPIRY,
    }
    refresh_payload = {
        'sub':  user_id,
        'type': 'refresh',
        'iat':  now,
        'exp':  now + REFRESH_TOKEN_EXPIRY,
    }

    access_token  = jwt.encode(access_payload,  secret, algorithm='HS256')
    refresh_token = jwt.encode(refresh_payload, secret, algorithm='HS256')
    return access_token, refresh_token


def verify_token(token: str, token_type: str = 'access') -> dict | None:
    """
    Decode and validate a JWT.
    Returns the payload dict on success, None on failure.
    """
    try:
        secret  = current_app.config['SECRET_KEY']
        payload = jwt.decode(token, secret, algorithms=['HS256'])
        if payload.get('type') != token_type:
            return None
        return payload
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None


def _extract_bearer_token() -> str | None:
    """Pull the raw token string from the Authorization header."""
    auth_header = request.headers.get('Authorization', '')
    if auth_header.startswith('Bearer '):
        return auth_header[7:]
    return None

# ─── Decorators ──────────────────────────────────────────────────────────────

def token_required(f):
    """Protect a route with a valid access JWT."""
    @wraps(f)
    def decorated(*args, **kwargs):
        token = _extract_bearer_token()
        if not token:
            return jsonify({'error': 'Access token missing'}), 401

        payload = verify_token(token, token_type='access')
        if not payload:
            return jsonify({'error': 'Invalid or expired access token'}), 401

        return f(payload['sub'], *args, **kwargs)
    return decorated


def refresh_required(f):
    """Protect a route that issues new tokens using a refresh JWT."""
    @wraps(f)
    def decorated(*args, **kwargs):
        token = _extract_bearer_token()
        if not token:
            return jsonify({'error': 'Refresh token missing'}), 401

        payload = verify_token(token, token_type='refresh')
        if not payload:
            return jsonify({'error': 'Invalid or expired refresh token'}), 401

        return f(payload['sub'], *args, **kwargs)
    return decorated
