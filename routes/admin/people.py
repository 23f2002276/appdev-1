from flask import flash, redirect, render_template, request, url_for

from routes.admin import bp
from schemas.forms import Form
from services.admin import people as service


@bp.get("/people")
def people():
    return render_template(
        "admin/people.html",
        **service.listing(
            request.args.get("q", "").strip(), request.args.get("role", "")
        ),
    )


@bp.route("/examiners/new", methods=["GET", "POST"])
def add_examiner():
    if request.method == "POST":
        service.add_examiner(Form(request.form))
        flash("Examiner added and approved.", "success")
        return redirect(url_for("admin.people", role="examiner"))
    return render_template("admin/examiner_form.html")


@bp.post("/people/<int:user_id>/status")
def user_status(user_id):
    role = service.set_status(user_id, request.form.get("status"))
    flash(
        "Account status updated. Reassign any affected slots when deactivating an examiner.",
        "success",
    )
    return redirect(url_for("admin.people", role=role))
