"""
Unit & integration tests for the Secure Auth System.
Run with:  python -m pytest tests.py -v
"""
import pytest
import json
from app import app, db

# ─── Fixtures ────────────────────────────────────────────────────────────────

@pytest.fixture
def client():
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    with app.app_context():
        db.create_all()
        yield app.test_client()
        db.drop_all()


def reg(client, username='alice', email='alice@example.com', password='SecurePass1!'):
    return client.post('/api/register', json={
        'username': username, 'email': email, 'password': password
    })

def login(client, identifier='alice', password='SecurePass1!'):
    return client.post('/api/login', json={
        'username': identifier, 'password': password
    })

def auth_header(token):
    return {'Authorization': f'Bearer {token}'}

# ─── Registration ─────────────────────────────────────────────────────────────

class TestRegister:
    def test_success(self, client):
        r = reg(client)
        assert r.status_code == 201
        data = r.get_json()
        assert data['user']['username'] == 'alice'

    def test_duplicate_username(self, client):
        reg(client)
        r = reg(client, email='other@example.com')
        assert r.status_code == 409
        assert 'Username' in r.get_json()['error']

    def test_duplicate_email(self, client):
        reg(client)
        r = reg(client, username='bob')
        assert r.status_code == 409
        assert 'Email' in r.get_json()['error']

    def test_short_password(self, client):
        r = reg(client, password='short')
        assert r.status_code == 400

    def test_missing_fields(self, client):
        r = client.post('/api/register', json={'username': 'x'})
        assert r.status_code == 400

# ─── Login ───────────────────────────────────────────────────────────────────

class TestLogin:
    def test_success(self, client):
        reg(client)
        r = login(client)
        assert r.status_code == 200
        data = r.get_json()
        assert 'access_token' in data
        assert 'refresh_token' in data

    def test_wrong_password(self, client):
        reg(client)
        r = login(client, password='wrongpass')
        assert r.status_code == 401

    def test_unknown_user(self, client):
        r = login(client, identifier='nobody')
        assert r.status_code == 401

    def test_login_by_email(self, client):
        reg(client)
        r = login(client, identifier='alice@example.com')
        assert r.status_code == 200

# ─── Protected Routes ─────────────────────────────────────────────────────────

class TestProfile:
    def _get_token(self, client):
        reg(client)
        return login(client).get_json()['access_token']

    def test_get_profile(self, client):
        token = self._get_token(client)
        r = client.get('/api/profile', headers=auth_header(token))
        assert r.status_code == 200
        assert r.get_json()['user']['username'] == 'alice'

    def test_no_token(self, client):
        r = client.get('/api/profile')
        assert r.status_code == 401

    def test_invalid_token(self, client):
        r = client.get('/api/profile', headers=auth_header('bad.token.here'))
        assert r.status_code == 401

    def test_update_profile(self, client):
        token = self._get_token(client)
        r = client.put('/api/profile',
                       headers=auth_header(token),
                       json={'full_name': 'Alice Smith'})
        assert r.status_code == 200
        assert r.get_json()['user']['full_name'] == 'Alice Smith'

# ─── Token Refresh ────────────────────────────────────────────────────────────

class TestRefresh:
    def test_refresh(self, client):
        reg(client)
        tokens = login(client).get_json()
        r = client.post('/api/refresh',
                        headers=auth_header(tokens['refresh_token']))
        assert r.status_code == 200
        assert 'access_token' in r.get_json()

    def test_access_token_rejected_as_refresh(self, client):
        reg(client)
        access = login(client).get_json()['access_token']
        r = client.post('/api/refresh', headers=auth_header(access))
        assert r.status_code == 401

# ─── Change Password ──────────────────────────────────────────────────────────

class TestChangePassword:
    def test_change_password(self, client):
        reg(client)
        token = login(client).get_json()['access_token']
        r = client.post('/api/change-password',
                        headers=auth_header(token),
                        json={'old_password': 'SecurePass1!',
                              'new_password': 'NewSecure99!'})
        assert r.status_code == 200
        # Confirm new password works
        r2 = login(client, password='NewSecure99!')
        assert r2.status_code == 200

    def test_wrong_old_password(self, client):
        reg(client)
        token = login(client).get_json()['access_token']
        r = client.post('/api/change-password',
                        headers=auth_header(token),
                        json={'old_password': 'wrong', 'new_password': 'NewSecure99!'})
        assert r.status_code == 401
