import logging
import os
from datetime import datetime, timezone

from flask import Flask
from flask_wtf.csrf import CSRFProtect

from config import Config
from db import init_db

csrf = CSRFProtect()


def create_app(config_overrides=None):
    app = Flask(__name__)
    app.config.from_object(Config)
    if config_overrides:
        app.config.update(config_overrides)

    logging.basicConfig(level=logging.INFO)
    csrf.init_app(app)

    # Tests may force demo mode by passing DB_AVAILABLE=False.
    if 'DB_AVAILABLE' not in (config_overrides or {}):
        init_db(app)

    from routes.admin import admin_bp
    from routes.auth import auth_bp
    from routes.courses import courses_bp
    from routes.student import student_bp
    from routes.views import views_bp
    app.register_blueprint(auth_bp)
    app.register_blueprint(views_bp)
    app.register_blueprint(courses_bp)
    app.register_blueprint(student_bp)
    app.register_blueprint(admin_bp, url_prefix='/admin')

    @app.context_processor
    def inject_globals():
        return {
            'now': datetime.now(timezone.utc),
            'demo_mode': not app.config.get('DB_AVAILABLE'),
        }

    return app


if __name__ == '__main__':
    port = int(os.environ.get('PORT', '5000'))
    debug = os.environ.get('FLASK_DEBUG') == '1'
    create_app().run(debug=debug, use_reloader=False, port=port)
