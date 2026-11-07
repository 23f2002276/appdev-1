import sqlite3

from flask import flash, render_template

from config.db import get_db
from config.errors import ValidationError


def register_errors(app):
    @app.errorhandler(ValidationError)
    def invalid_form(error):
        get_db().rollback()
        flash(str(error), "danger")
        return render_template("error.html", code=422, message=str(error)), 422

    @app.errorhandler(sqlite3.IntegrityError)
    def integrity_error(_error):
        get_db().rollback()
        return render_template(
            "error.html",
            code=409,
            message="This change conflicts with an existing record. Check for duplicate email, course code, or booking.",
        ), 409

    @app.errorhandler(400)
    @app.errorhandler(403)
    @app.errorhandler(404)
    @app.errorhandler(413)
    def http_error(error):
        return render_template(
            "error.html", code=error.code, message=error.description
        ), error.code
