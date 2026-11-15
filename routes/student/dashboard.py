from flask import g, render_template

from routes.student import bp
from services.student import dashboard as service
from web.security import roles


@bp.get("/")
@roles("student")
def dashboard():
    return render_template("student/dashboard.html", **service.overview(g.user["id"]))
