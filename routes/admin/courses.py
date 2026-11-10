from flask import flash, redirect, render_template, request, url_for

from routes.admin import bp
from schemas.forms import Form
from services.admin import courses as service


@bp.route("/courses", methods=["GET", "POST"])
def courses():
    if request.method == "POST":
        service.save(Form(request.form))
        flash("Course created.", "success")
        return redirect(url_for("admin.courses"))
    return render_template(
        "admin/courses.html", **service.listing(request.args.get("q", "").strip())
    )


@bp.route("/courses/<int:course_id>/edit", methods=["GET", "POST"])
def edit_course(course_id):
    if request.method == "POST":
        service.save(Form(request.form), course_id)
        flash("Course updated.", "success")
        return redirect(url_for("admin.courses"))
    return render_template("admin/course_form.html", course=service.get(course_id))


@bp.post("/courses/<int:course_id>/archive")
def archive_course(course_id):
    service.archive(course_id)
    flash(
        "Course removed from the active catalogue. Its history is retained.", "success"
    )
    return redirect(url_for("admin.courses"))
