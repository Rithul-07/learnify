"""Tests that run without PostgreSQL, using the demo data in mock_data.py."""
import pytest

from app import create_app
from routes.admin import _slugify
from tests.conftest import login_as

PUBLIC_PAGES = ['/', '/login', '/register', '/courses',
                '/courses/html-css-foundations', '/courses/python-for-beginners']


@pytest.mark.parametrize('path', PUBLIC_PAGES)
def test_public_pages_render(client, path):
    assert client.get(path).status_code == 200


def test_unknown_course_redirects_to_list(client):
    resp = client.get('/courses/does-not-exist')
    assert resp.status_code == 302
    assert resp.headers['Location'].endswith('/courses')


@pytest.mark.parametrize('path', ['/dashboard', '/admin/dashboard'])
def test_protected_pages_require_login(client, path):
    resp = client.get(path)
    assert resp.status_code == 302
    assert '/login' in resp.headers['Location']


def test_student_cannot_open_admin_pages(client):
    login_as(client, 'student')
    resp = client.get('/admin/dashboard')
    assert resp.status_code == 302
    assert resp.headers['Location'].endswith('/')


@pytest.mark.parametrize('path', ['/dashboard', '/progress/html-css-foundations'])
def test_student_pages(client, path):
    login_as(client, 'student')
    assert client.get(path).status_code == 200


@pytest.mark.parametrize('path', ['/admin/dashboard', '/admin/manage-students',
                                  '/admin/post-course'])
def test_admin_pages(client, path):
    login_as(client, 'admin')
    assert client.get(path).status_code == 200


def test_course_search_filters_results(client):
    html = client.get('/courses?q=python').get_data(as_text=True)
    assert 'Python for Beginners' in html
    assert 'HTML &amp; CSS Foundations' not in html


def _register(client, **overrides):
    form = {'full_name': 'Asha Rao', 'username': 'asha', 'email': 'asha@example.com',
            'password': 'longpassword', 'confirm_password': 'longpassword'}
    form.update(overrides)
    return client.post('/register', data=form, follow_redirects=True)


def test_register_rejects_short_password(client):
    html = _register(client, password='short', confirm_password='short').get_data(as_text=True)
    assert 'at least 7 characters' in html


def test_register_rejects_wrong_admin_key(client):
    html = _register(client, admin_key='guess').get_data(as_text=True)
    assert 'Invalid admin secret key' in html


def test_admin_key_disabled_when_not_configured():
    app = create_app({'TESTING': True, 'SECRET_KEY': 't', 'WTF_CSRF_ENABLED': False,
                      'DB_AVAILABLE': False, 'ADMIN_SECRET_KEY': None})
    html = _register(app.test_client(), admin_key='').get_data(as_text=True)
    assert 'Registration successful' in html
    html = _register(app.test_client(), admin_key='anything').get_data(as_text=True)
    assert 'Invalid admin secret key' in html


def test_demo_admin_login(client):
    resp = client.post('/login', data={'email': 'admin@learnify.com',
                                       'password': 'admin123'})
    assert resp.headers['Location'].endswith('/admin/dashboard')


def test_post_without_csrf_token_is_rejected():
    app = create_app({'TESTING': True, 'SECRET_KEY': 't', 'DB_AVAILABLE': False})
    resp = app.test_client().post('/login', data={'email': 'a@b.co', 'password': 'x'})
    assert resp.status_code == 400


def test_forms_include_csrf_token():
    app = create_app({'TESTING': True, 'SECRET_KEY': 't', 'DB_AVAILABLE': False})
    html = app.test_client().get('/login').get_data(as_text=True)
    assert 'name="csrf_token"' in html


@pytest.mark.parametrize('title, slug', [
    ('Intro to Go!', 'intro-to-go'),
    ('  C++   & Rust  ', 'c-rust'),
    ('already-slugged', 'already-slugged'),
])
def test_slugify(title, slug):
    assert _slugify(title) == slug


def test_logout_is_post_only(client):
    login_as(client, 'student')
    assert client.get('/logout').status_code == 405
    client.post('/logout')
    with client.session_transaction() as sess:
        assert 'user_id' not in sess


def test_demo_banner_shown_in_demo_mode(client):
    assert 'Demo mode' in client.get('/').get_data(as_text=True)


def test_demo_login_disabled_without_demo_mode():
    app = create_app({'TESTING': True, 'SECRET_KEY': 't', 'WTF_CSRF_ENABLED': False,
                      'DB_AVAILABLE': False, 'DEMO_MODE': False})
    client = app.test_client()
    resp = client.post('/login', data={'email': 'admin@learnify.com', 'password': 'admin123'})
    assert resp.headers['Location'].endswith('/login')
    with client.session_transaction() as sess:
        assert 'user_id' not in sess
