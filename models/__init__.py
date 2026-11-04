from pathlib import Path

from flask import current_app
from werkzeug.security import generate_password_hash

from config.db import get_db, query
from config.utils import now_string


def initialize_database():
    db = get_db()
    schema = Path(__file__).resolve().parent.parent / "schemas" / "database.sql"
    db.executescript(schema.read_text())
    if not query("SELECT id FROM users WHERE role='admin'", one=True):
        from .accounts import create

        create(
            "admin",
            "Administrator",
            current_app.config["ADMIN_EMAIL"],
            generate_password_hash(current_app.config["ADMIN_PASSWORD"]),
            "",
            "",
            "active",
            now_string(),
        )
    db.commit()
