from flask import flash, g, redirect, render_template, request, url_for

from routes.teacher import bp
from schemas.forms import Form
from services.teacher import evaluations as service


@bp.get("/students")
def students():
    return render_template("examiner/students.html", **service.students(g.user["id"]))


@bp.route("/bookings/<int:booking_id>/evaluate", methods=["GET", "POST"])
def evaluate(booking_id):
    if request.method == "POST":
        service.submit(booking_id, g.user["id"], Form(request.form))
        flash(
            "Evaluation submitted. The administrator controls result publication.",
            "success",
        )
        return redirect(url_for("student.booking_detail", booking_id=booking_id))
    return render_template(
        "examiner/evaluate.html", **service.form_data(booking_id, g.user["id"])
    )
