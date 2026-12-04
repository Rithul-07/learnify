import os
import secrets
import warnings


def _secret_key():
    key = os.environ.get('SECRET_KEY')
    if key:
        return key
    # No hard-coded fallback: a key committed to git lets anyone forge sessions.
    warnings.warn('SECRET_KEY is not set; using a random key. '
                  'Sessions will reset whenever the server restarts.')
    return secrets.token_hex(32)


class Config:
    SECRET_KEY = _secret_key()

    # Registering with this key creates an admin account.
    # Left unset, admin self-registration is disabled.
    ADMIN_SECRET_KEY = os.environ.get('ADMIN_SECRET_KEY')

    # Allows the hard-coded demo logins when no database is connected.
    # Never set this in production.
    DEMO_MODE = os.environ.get('DEMO_MODE') == '1'

    PG_HOST = os.environ.get('PG_HOST', 'localhost')
    PG_USER = os.environ.get('PG_USER', 'postgres')
    PG_PASSWORD = os.environ.get('PG_PASSWORD', '')
    PG_DB = os.environ.get('PG_DB', 'learnify')
    PG_PORT = os.environ.get('PG_PORT', '5432')

    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    SESSION_COOKIE_SECURE = os.environ.get('SESSION_COOKIE_SECURE') == '1'
