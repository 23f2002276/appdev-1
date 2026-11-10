from flask import flash, g, redirect, render_template, request, url_for

from routes.admin import bp
from schemas.forms import Form
from services.admin import bookings as service


@bp.get("/bookings")
def bookings():
    return render_template(
        "admin/bookings.html",
        **service.listing(
            request.args.get("q", "").strip(), request.args.get("status", "")
        ),
    )


@bp.route("/bookings/<int:booking_id>/reschedule", methods=["GET", "POST"])
def reschedule(booking_id):
    if request.method == "POST":
        service.reschedule(booking_id, Form(request.form), g.user["id"])
        flash("Booking rescheduled. The previous slot has been released.", "success")
        return redirect(url_for("admin.bookings"))
    return render_template("admin/reschedule.html", **service.form_data(booking_id))


@bp.post("/bookings/<int:booking_id>/cancel")
def cancel_booking(booking_id):
    service.cancel(booking_id, Form(request.form), g.user["id"])
    flash("Booking cancelled. The record remains in the student history.", "success")
    return redirect(url_for("admin.bookings"))
