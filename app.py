from flask import Flask

from config.cli import register_commands
from config.config import configure_app
from config.db import close_db
from models import initialize_database
from routes import register_routes
from web.errors import register_errors
from web.hooks import register_hooks
from web.templating import register_templates


def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    configure_app(app, test_config)
    app.teardown_appcontext(close_db)
    register_hooks(app)
    register_errors(app)
    register_templates(app)
    register_routes(app)
    register_commands(app)
    with app.app_context():
        initialize_database()
    return app


if __name__ == "__main__":
    create_app().run()
