import hmac

from flask import abort, flash, g, redirect, request, session, url_for

from config.db import begin_write
from models import accounts


def register_hooks(app):
    @app.before_request
    def prepare_request():
        g.user = accounts.by_id(session["user_id"]) if session.get("user_id") else None
        if g.user and g.user["status"] != "active":
            session.clear()
            g.user = None
            if request.endpoint not in ("auth.login", "auth.register", "static"):
                flash(
                    "Your account is awaiting approval or has been deactivated.",
                    "warning",
                )
                return redirect(url_for("auth.login"))
        if request.method == "POST":
            token = session.get("csrf_token", "")
            if not token or not hmac.compare_digest(
                token.encode(), request.form.get("csrf_token", "").encode()
            ):
                abort(
                    400, description="The form expired. Reload the page and try again."
                )
            begin_write()

    @app.after_request
    def finish_request(response):
        db = g.get("db")
        if db is not None:
            db.commit() if response.status_code < 400 else db.rollback()
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "SAMEORIGIN"
        image_sources = "'self' data:"
        if request.endpoint == "index":
            image_sources += " https://images.shiksha.com"
        response.headers["Content-Security-Policy"] = (
            f"default-src 'self'; style-src 'self'; img-src {image_sources}; form-action 'self'; frame-ancestors 'self'; base-uri 'self'"
        )
        if g.get("user"):
            response.headers["Cache-Control"] = "no-store"
        elif response.mimetype == "text/html":
            response.headers["Cache-Control"] = "no-cache"
        return response
