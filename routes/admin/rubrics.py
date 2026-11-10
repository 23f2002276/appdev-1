from flask import flash, redirect, render_template, request, url_for

from routes.admin import bp
from schemas.forms import Form
from services.admin import rubrics as service


@bp.route("/examinations/<int:exam_id>/rubrics/new", methods=["GET", "POST"])
@bp.route(
    "/examinations/<int:exam_id>/rubrics/<int:rubric_id>/edit", methods=["GET", "POST"]
)
def rubric_form(exam_id, rubric_id=None):
    if request.method == "POST":
        service.save(exam_id, Form(request.form), rubric_id)
        flash("Rubric saved.", "success")
        return redirect(url_for("admin.exam_detail", exam_id=exam_id))
    return render_template(
        "admin/rubric_form.html", **service.form_data(exam_id, rubric_id)
    )


@bp.post("/examinations/<int:exam_id>/rubrics/<int:rubric_id>/delete")
def delete_rubric(exam_id, rubric_id):
    service.delete(exam_id, rubric_id)
    flash("Rubric removed.", "success")
    return redirect(url_for("admin.exam_detail", exam_id=exam_id))
