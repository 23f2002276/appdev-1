from flask import g, render_template

from routes.teacher import bp
from services.teacher import dashboard as service


@bp.get("/")
def dashboard():
    return render_template("examiner/dashboard.html", **service.overview(g.user["id"]))
