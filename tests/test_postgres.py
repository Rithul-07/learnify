"""Integration tests against a real PostgreSQL server.

Skipped unless TEST_PG_HOST is set. Each run creates a fresh
``learnify_test`` database from postgres_schema.sql, e.g.:

    TEST_PG_HOST=localhost TEST_PG_USER=postgres TEST_PG_PASSWORD=secret pytest
"""
import os
from pathlib import Path

import psycopg2
import pytest

from app import create_app

HOST = os.environ.get('TEST_PG_HOST')
pytestmark = pytest.mark.skipif(not HOST, reason='TEST_PG_HOST not set')

SCHEMA = Path(__file__).resolve().parent.parent / 'postgres_schema.sql'
DB_NAME = 'learnify_test'


def _conn_args(dbname):
    return dict(host=HOST, dbname=dbname,
                user=os.environ.get('TEST_PG_USER', 'postgres'),
                password=os.environ.get('TEST_PG_PASSWORD', ''),
                port=os.environ.get('TEST_PG_PORT', '5432'))


@pytest.fixture(scope='module')
def pg_app():
    admin = psycopg2.connect(**_conn_args('postgres'))
    admin.autocommit = True
    with admin.cursor() as cur:
        cur.execute(f'DROP DATABASE IF EXISTS {DB_NAME}')
        cur.execute(f'CREATE DATABASE {DB_NAME}')
    conn = psycopg2.connect(**_conn_args(DB_NAME))
    with conn, conn.cursor() as cur:
        cur.execute(SCHEMA.read_text())
    conn.close()

    args = _conn_args(DB_NAME)
    app = create_app({
        'TESTING': True, 'SECRET_KEY': 'test', 'WTF_CSRF_ENABLED': False,
        'ADMIN_SECRET_KEY': 'admin-key',
        'PG_HOST': args['host'], 'PG_USER': args['user'],
        'PG_PASSWORD': args['password'], 'PG_DB': DB_NAME, 'PG_PORT': args['port'],
    })
    # create_app checks the connection at startup; make sure it worked.
    assert app.config['DB_AVAILABLE']
    yield app
    admin.cursor().execute(f'DROP DATABASE IF EXISTS {DB_NAME} WITH (FORCE)')
    admin.close()


def _query(sql, params=()):
    conn = psycopg2.connect(**_conn_args(DB_NAME))
    with conn, conn.cursor() as cur:
        cur.execute(sql, params)
        rows = cur.fetchall()
    conn.close()
    return rows


def _register_and_login(client, name, admin_key=''):
    client.post('/register', data={
        'full_name': name.title(), 'username': name, 'email': f'{name}@example.com',
        'password': 'longpassword', 'confirm_password': 'longpassword',
        'admin_key': admin_key})
    return client.post('/login', data={'email': f'{name}@example.com',
                                       'password': 'longpassword'})


def test_full_course_lifecycle(pg_app):
    admin = pg_app.test_client()
    resp = _register_and_login(admin, 'teacher', admin_key='admin-key')
    assert resp.headers['Location'].endswith('/admin/dashboard')

    # Course with two sections; uses RETURNING id instead of MySQL's lastrowid.
    admin.post('/admin/post-course', data={
        'title': 'Go Concurrency', 'description': 'Goroutines and channels',
        'category_id': 1, 'level': 'intermediate', 'status': 'published',
        'section_title_0': 'Basics', 'lesson_title_0_0': 'Goroutines',
        'section_title_1': 'Channels', 'lesson_title_1_0': 'Unbuffered',
    })
    rows = _query('SELECT s.title, l.title AS lesson FROM sections s '
                  'JOIN lessons l ON l.section_id = s.id ORDER BY s.position')
    assert [(r[0], r[1]) for r in rows] == [('Basics', 'Goroutines'),
                                            ('Channels', 'Unbuffered')]
    assert admin.get('/admin/dashboard').status_code == 200

    student = pg_app.test_client()
    assert _register_and_login(student, 'learner').headers['Location'].endswith('/dashboard')

    # Search is case-insensitive (ILIKE) and returns real DB rows.
    html = student.get('/courses?q=GO').get_data(as_text=True)
    assert 'Go Concurrency' in html

    student.post('/courses/go-concurrency/enroll')
    lesson_ids = [r[0] for r in _query('SELECT id FROM lessons ORDER BY id')]
    for lesson_id in lesson_ids:
        # Completing twice must not fail (ON CONFLICT upsert).
        student.post(f'/courses/go-concurrency/complete-lesson/{lesson_id}')
        student.post(f'/courses/go-concurrency/complete-lesson/{lesson_id}')

    assert len(_query('SELECT 1 FROM certificates')) == 1
    html = student.get('/dashboard').get_data(as_text=True)
    assert 'Go Concurrency' in html


def test_admin_can_deactivate_user(pg_app):
    admin = pg_app.test_client()
    _register_and_login(admin, 'boss', admin_key='admin-key')
    student_id = _query("SELECT id FROM users WHERE username='learner'")[0][0]
    admin.post(f'/admin/toggle-user/{student_id}')
    html = _register_and_login(pg_app.test_client(), 'learner')
    assert html.headers['Location'].endswith('/login')
    assert _query('SELECT is_active FROM users WHERE id=%s', (student_id,))[0][0] is False


def test_duplicate_registration_is_rejected(pg_app):
    client = pg_app.test_client()
    data = {'full_name': 'X', 'username': 'learner', 'email': 'other@example.com',
            'password': 'longpassword', 'confirm_password': 'longpassword'}
    html = client.post('/register', data=data, follow_redirects=True).get_data(as_text=True)
    assert 'already exists' in html


def test_no_demo_banner_with_database(pg_app):
    assert 'Demo mode' not in pg_app.test_client().get('/').get_data(as_text=True)


def test_cannot_complete_lessons_without_enrollment_or_from_other_course(pg_app):
    admin = pg_app.test_client()
    _register_and_login(admin, 'author', admin_key='admin-key')
    admin.post('/admin/post-course', data={
        'title': 'Tiny Course', 'description': 'One lesson', 'category_id': 1,
        'status': 'published', 'section_title_0': 'Only', 'lesson_title_0_0': 'Hello'})
    tiny_lesson = _query("SELECT l.id FROM lessons l JOIN courses c ON c.id=l.course_id "
                         "WHERE c.slug='tiny-course'")[0][0]
    other_lesson = _query("SELECT l.id FROM lessons l JOIN courses c ON c.id=l.course_id "
                          "WHERE c.slug='go-concurrency' LIMIT 1")[0][0]

    student = pg_app.test_client()
    _register_and_login(student, 'cheater')
    cheater = _query("SELECT id FROM users WHERE username='cheater'")[0][0]

    # Not enrolled: nothing is recorded.
    student.post(f'/courses/tiny-course/complete-lesson/{tiny_lesson}')
    assert _query('SELECT 1 FROM lesson_progress WHERE user_id=%s', (cheater,)) == []

    # Enrolled, but posting a lesson from a different course is rejected.
    student.post('/courses/tiny-course/enroll')
    student.post(f'/courses/tiny-course/complete-lesson/{other_lesson}')
    assert _query('SELECT 1 FROM lesson_progress WHERE user_id=%s', (cheater,)) == []
    assert _query('SELECT 1 FROM certificates WHERE user_id=%s', (cheater,)) == []
