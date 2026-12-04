"""PostgreSQL access helpers.

One connection is opened per request and stored on ``flask.g``. It is
rolled back and closed when the request ends, so a failed query can never
leave a shared connection stuck in an aborted transaction.
"""
import logging

import psycopg2
from flask import current_app, g
from psycopg2.extras import RealDictCursor

log = logging.getLogger(__name__)


def _connect(config):
    return psycopg2.connect(
        host=config['PG_HOST'],
        user=config['PG_USER'],
        password=config['PG_PASSWORD'],
        dbname=config['PG_DB'],
        port=config['PG_PORT'],
        connect_timeout=2,
        cursor_factory=RealDictCursor,  # rows come back as dicts
    )


def get_db():
    """Return this request's connection, opening it on first use."""
    if 'db' not in g:
        g.db = _connect(current_app.config)
    return g.db


def close_db(exc=None):
    conn = g.pop('db', None)
    if conn is None:
        return
    if exc is not None:
        conn.rollback()
    conn.close()


def init_db(app):
    """Check the database once at startup and register request teardown.

    Sets ``app.config['DB_AVAILABLE']``. When the database cannot be reached
    the app runs in demo mode with the data in ``mock_data.py``.
    """
    app.teardown_appcontext(close_db)
    try:
        _connect(app.config).close()
        app.config['DB_AVAILABLE'] = True
        log.info('PostgreSQL connected.')
    except psycopg2.Error as e:
        app.config['DB_AVAILABLE'] = False
        log.warning('PostgreSQL unavailable (%s); running in demo mode.', e)


def db_available():
    return current_app.config.get('DB_AVAILABLE', False)
