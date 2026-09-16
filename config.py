import os


class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'learnify-dev-secret-key-2026')

    # Admin registration secret
    ADMIN_SECRET_KEY = os.environ.get('ADMIN_SECRET_KEY', 'learnify-admin-secret')

    # PostgreSQL settings
    PG_HOST = os.environ.get('PG_HOST', 'localhost')
    PG_USER = os.environ.get('PG_USER', 'postgres')
    PG_PASSWORD = os.environ.get('PG_PASSWORD', 'your_password_here')
    PG_DB = os.environ.get('PG_DB', 'learnify')
    PG_PORT = os.environ.get('PG_PORT', '5432')

    # Session
    SESSION_PERMANENT = False
    SESSION_TYPE = 'filesystem'