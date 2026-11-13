from flask import flash, g, redirect, render_template, request, url_for

from routes.teacher import bp
from schemas.forms import Form
from services.teacher import slots as service


@bp.route("/examinations/<int:exam_id>/slots/new", methods=["GET", "POST"])
@bp.route("/slots/<int:slot_id>/edit", methods=["GET", "POST"])
def slot_form(exam_id=None, slot_id=None):
    if request.method == "POST":
        exam_id = service.save(g.user["id"], Form(request.form), exam_id, slot_id)
        flash("Slot saved.", "success")
        return redirect(url_for("examiner.exam_detail", exam_id=exam_id))
    return render_template(
        "examiner/slot_form.html", **service.form_data(g.user["id"], exam_id, slot_id)
    )


@bp.post("/slots/<int:slot_id>/delete")
def delete_slot(slot_id):
    exam_id = service.delete(slot_id, g.user["id"])
    flash("Slot removed. Historical records are retained.", "success")
    return redirect(url_for("examiner.exam_detail", exam_id=exam_id))
