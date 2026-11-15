from flask import flash, g, redirect, render_template, url_for

from routes.student import bp
from services import shared
from services.student import bookings as service
from web.security import roles


@bp.post("/slots/<int:slot_id>/book")
@roles("student")
def book(slot_id):
    booking_id = service.book(slot_id, g.user["id"])
    flash("Your examination slot is booked.", "success")
    return redirect(url_for("student.booking_detail", booking_id=booking_id))


@bp.post("/bookings/<int:booking_id>/cancel")
@roles("student")
def cancel(booking_id):
    service.cancel(booking_id, g.user["id"])
    flash("Booking cancelled. You can book again while booking is open.", "success")
    return redirect(url_for("student.history"))


@bp.get("/history")
@roles("student")
def history():
    return render_template("student/history.html", **service.history(g.user["id"]))


@bp.get("/bookings/<int:booking_id>")
@roles("admin", "examiner", "student")
def booking_detail(booking_id):
    return render_template(
        "booking_detail.html", **shared.booking_detail(booking_id, g.user)
    )
