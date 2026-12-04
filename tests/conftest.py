import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app  # noqa: E402


@pytest.fixture
def app():
    """App in demo mode (no database), CSRF off so forms can be posted."""
    return create_app({
        'TESTING': True,
        'SECRET_KEY': 'test',
        'WTF_CSRF_ENABLED': False,
        'DB_AVAILABLE': False,
        'DEMO_MODE': True,
        'ADMIN_SECRET_KEY': 'right-key',
    })


@pytest.fixture
def client(app):
    return app.test_client()


def login_as(client, role):
    with client.session_transaction() as sess:
        sess['user_id'] = 1 if role == 'admin' else 2
        sess['username'] = role
        sess['full_name'] = role.title()
        sess['role'] = role
