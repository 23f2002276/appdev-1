from flask import render_template

from routes.admin import bp
from services.admin import dashboard as service


@bp.get("/")
def dashboard():
    return render_template("admin/dashboard.html", **service.overview())
