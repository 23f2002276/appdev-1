from werkzeug.exceptions import NotFound

from config.errors import ValidationError
from config.utils import now_string
from models import shared
from models.student import bookings
from services.shared import (
    examination,
    record_event,
    require_record,
    validate_target,
    window_open,
)


def book(slot_id, student_id):
    slot = require_record(shared.slot(slot_id))
    exam = examination(slot["exam_id"])
    if not window_open(exam, "booking"):
        raise ValidationError("Student booking is closed for this examination.")
    if bookings.active(student_id, exam["id"]):
        raise ValidationError("You already have a booking for this examination.")
    validate_target(slot, student_id)
    booking_id = bookings.create(student_id, exam["id"], slot_id, now_string())
    record_event(booking_id, student_id, "booked", new_slot=slot_id)
    return booking_id


def cancel(booking_id, student_id):
    booking = require_record(shared.booking(booking_id))
    if booking["student_id"] != student_id:
        raise NotFound()
    current_time = now_string()
    if (
        booking["status"] != "booked"
        or current_time >= booking["booking_end"]
        or current_time >= booking["start_at"]
    ):
        raise ValidationError(
            "Only booked examinations before their booking deadline may be cancelled."
        )
    shared.update_booking_status(booking_id, "cancelled")
    record_event(
        booking_id, student_id, "cancelled by student", old_slot=booking["slot_id"]
    )


def history(student_id):
    return {"bookings": bookings.history(student_id)}
