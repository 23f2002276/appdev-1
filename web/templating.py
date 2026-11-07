import secrets
from pathlib import Path

from flask import session

from config.utils import now_string
from services.shared import slot_state, window_open


def csrf_token():
    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_hex(32)
    return session["csrf_token"]


def register_templates(app):
    @app.context_processor
    def template_helpers():
        return {
            "csrf_token": csrf_token,
            "now_string": now_string,
            "window_open": window_open,
            "slot_state": slot_state,
            "timezone": app.config["TIMEZONE"],
            "style_version": (Path(app.static_folder) / "style.css").stat().st_mtime_ns,
        }

    @app.template_filter("display_time")
    def display_time(value):
        return value.replace("T", " ")[:16] if value else "—"

    @app.template_filter("label")
    def label(value):
        return value.replace("_", " ").title()
