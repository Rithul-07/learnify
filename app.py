import os

from flask import Flask
from config import Config


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # ── Try to initialize PostgreSQL ──────────────────────────────
    app.config['MYSQL_AVAILABLE'] = False
    app.mysql = None
    
    try:
        import psycopg2
        from psycopg2.extras import RealDictCursor
        
        # We create a dummy class to mock the `mysql.connection.cursor()` 
        # and `mysql.connection.commit()` interface used in routes
        class PGConnection:
            def __init__(self, app):
                self.app = app
                
            @property
            def connection(self):
                # Return a new connection per request, or we could pool. 
                # For simplicity, returning a new one.
                # A better approach is connecting per request, but the existing code
                # expects `current_app.mysql.connection`.
                # We will just return a single persistent connection here,
                # though psycopg2 connection pool is better for prod.
                if not hasattr(self, '_conn') or self._conn.closed:
                    self._conn = psycopg2.connect(
                        host=self.app.config['PG_HOST'],
                        user=self.app.config['PG_USER'],
                        password=self.app.config['PG_PASSWORD'],
                        dbname=self.app.config['PG_DB'],
                        port=self.app.config['PG_PORT'],
                        connect_timeout=2
                    )
                return self._conn
                
        # Test connection once at startup
        test_conn = psycopg2.connect(
            host=app.config['PG_HOST'],
            user=app.config['PG_USER'],
            password=app.config['PG_PASSWORD'],
            dbname=app.config['PG_DB'],
            port=app.config['PG_PORT'],
            connect_timeout=2
        )
        test_conn.close()
        
        # The routes expect `cur = current_app.mysql.connection.cursor()`
        # We need to make sure cursor() returns a RealDictCursor
        class PGMock:
            def __init__(self, app):
                self.conn_manager = PGConnection(app)
                
            @property
            def connection(self):
                conn = self.conn_manager.connection
                # We need to patch the cursor method to use RealDictCursor
                original_cursor = conn.cursor
                def cursor_patch(*args, **kwargs):
                    kwargs['cursor_factory'] = RealDictCursor
                    return original_cursor(*args, **kwargs)
                conn.cursor = cursor_patch
                return conn
                
        app.mysql = PGMock(app)
        app.config['MYSQL_AVAILABLE'] = True
        print("PostgreSQL connected successfully.")
    except Exception as e:
        print(f"PostgreSQL connection failed: {e}. Falling back to Mock Mode.")
        app.config['MYSQL_AVAILABLE'] = False
        app.mysql = None

    # ── Register Blueprints ──────────────────────────────────
    from routes.auth import auth_bp
    app.register_blueprint(auth_bp)

    from routes.views import views_bp
    app.register_blueprint(views_bp)

    from routes.courses import courses_bp
    app.register_blueprint(courses_bp)

    from routes.student import student_bp
    app.register_blueprint(student_bp)

    from routes.admin import admin_bp
    app.register_blueprint(admin_bp, url_prefix='/admin')

    # ── Jinja2 context processor ─────────────────────────────
    @app.context_processor
    def inject_now():
        from datetime import datetime
        return {'now': datetime.utcnow()}

    return app


app = create_app()

if __name__ == '__main__':
    port = int(os.environ.get('PORT', '5000'))
    app.run(debug=True, use_reloader=False, port=port)
