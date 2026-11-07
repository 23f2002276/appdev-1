from flask import (
    Blueprint,
    flash,
    g,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

from schemas.forms import Form
from services import auth as service
from web.security import roles

bp = Blueprint("auth", __name__)


@bp.route("/login", methods=["GET", "POST"])
def login():
    if g.user:
        return redirect(url_for("index"))
    if request.method == "POST":
        try:
            user = service.authenticate(
                request.form.get("email", ""), request.form.get("password", "")
            )
        except service.LoginError as error:
            flash(str(error), error.category)
        else:
            session.clear()
            session["user_id"] = user["id"]
            session.permanent = True
            return redirect(url_for("index"))
    return render_template("auth/login.html")


@bp.route("/register", methods=["GET", "POST"])
def register():
    if g.user:
        return redirect(url_for("index"))
    if request.method == "POST":
        role = service.register(Form(request.form))
        flash(
            "Registration received. An administrator must approve your examiner account."
            if role == "examiner"
            else "Account created. Sign in to book your examinations.",
            "success",
        )
        return redirect(url_for("auth.login"))
    return render_template("auth/register.html")


@bp.post("/logout")
def logout():
    session.clear()
    return redirect(url_for("auth.login"))


@bp.route("/profile", methods=["GET", "POST"])
@roles("admin", "examiner", "student")
def profile():
    if request.method == "POST":
        service.update_profile(g.user, Form(request.form))
        flash("Profile updated.", "success")
        return redirect(url_for("auth.profile"))
    return render_template("auth/profile.html")
