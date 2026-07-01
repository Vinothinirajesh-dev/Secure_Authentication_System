-- ============================================================
--  Secure Auth System — PostgreSQL Schema
-- ============================================================

-- Create the database (run this as a superuser if needed)
-- CREATE DATABASE auth_db;

-- Connect to auth_db before running the rest:
-- \c auth_db

-- Users table
CREATE TABLE IF NOT EXISTS users (
    id            SERIAL PRIMARY KEY,
    username      VARCHAR(50)  NOT NULL UNIQUE,
    email         VARCHAR(120) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    full_name     VARCHAR(100),
    is_active     BOOLEAN      NOT NULL DEFAULT TRUE,
    role          VARCHAR(20)  NOT NULL DEFAULT 'user',
    created_at    TIMESTAMP    NOT NULL DEFAULT NOW(),
    last_login    TIMESTAMP
);

-- Indexes for fast lookups on login
CREATE INDEX IF NOT EXISTS idx_users_username ON users(username);
CREATE INDEX IF NOT EXISTS idx_users_email    ON users(email);

-- Optional: token blocklist for proper logout / revocation
-- (Requires Redis or a similar fast store in production;
--  this table can be used as a simple fallback.)
CREATE TABLE IF NOT EXISTS revoked_tokens (
    jti        VARCHAR(64) PRIMARY KEY,   -- JWT ID (add jti claim when generating tokens)
    revoked_at TIMESTAMP NOT NULL DEFAULT NOW(),
    expires_at TIMESTAMP NOT NULL
);

-- Auto-clean expired entries (cron or pg_cron)
-- DELETE FROM revoked_tokens WHERE expires_at < NOW();
