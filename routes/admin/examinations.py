from flask import flash, redirect, render_template, request, url_for

from routes.admin import bp
from schemas.forms import Form
from services.admin import examinations as service


@bp.get("/examinations")
def examinations():
    return render_template(
        "admin/examinations.html", **service.listing(request.args.get("q", "").strip())
    )


@bp.route("/examinations/new", methods=["GET", "POST"])
@bp.route("/examinations/<int:exam_id>/edit", methods=["GET", "POST"])
def exam_form(exam_id=None):
    if request.method == "POST":
        exam_id = service.save(Form(request.form), exam_id)
        flash(
            "Examination saved. Use phase controls to open or close each period.",
            "success",
        )
        return redirect(url_for("admin.exam_detail", exam_id=exam_id))
    return render_template("admin/exam_form.html", **service.form_data(exam_id))


@bp.get("/examinations/<int:exam_id>")
def exam_detail(exam_id):
    return render_template("admin/exam_detail.html", **service.detail(exam_id))


@bp.post("/examinations/<int:exam_id>/state")
def exam_state(exam_id):
    service.set_state(exam_id, request.form.get("status"))
    flash("Examination phase updated. The configured dates still apply.", "success")
    return redirect(url_for("admin.exam_detail", exam_id=exam_id))


@bp.post("/examinations/<int:exam_id>/archive")
def archive_exam(exam_id):
    service.archive(exam_id)
    flash("Examination removed from the catalogue. All history is retained.", "success")
    return redirect(url_for("admin.examinations"))


@bp.post("/examinations/<int:exam_id>/publish")
def publish(exam_id):
    value = request.form.get("published")
    service.publish(exam_id, value)
    flash(
        "Results published." if value == "1" else "Results hidden from students.",
        "success",
    )
    return redirect(url_for("admin.exam_detail", exam_id=exam_id))
