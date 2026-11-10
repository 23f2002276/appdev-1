from config.errors import ValidationError
from config.utils import now_string
from models import shared
from models.admin import bookings
from services.shared import record_event, require_record, validate_target


def listing(search, status):
    return {
        "bookings": bookings.search(search, status),
        "search": search,
        "status": status,
    }


def require_reschedulable(booking_id):
    booking = require_record(shared.booking(booking_id))
    if booking["status"] != "booked":
        raise ValidationError("Only bookings awaiting evaluation can be rescheduled.")
    if booking["exam_status"] in ("archived", "completed"):
        raise ValidationError("This examination no longer accepts schedule changes.")
    return booking


def form_data(booking_id):
    booking = require_reschedulable(booking_id)
    return {
        "booking": booking,
        "slots": bookings.replacement_slots(
            booking["exam_id"], booking["slot_id"], now_string()
        ),
    }


def reschedule(booking_id, form, actor_id):
    booking = require_reschedulable(booking_id)
    slot_id = form.number("slot_id", "Slot", 1, integer=True)
    target = shared.slot(slot_id)
    if (
        not target
        or target["exam_id"] != booking["exam_id"]
        or slot_id == booking["slot_id"]
    ):
        raise ValidationError("Choose a different slot in the same examination.")
    validate_target(target, booking["student_id"], booking_id)
    reason = form.required("reason", limit=1000)
    bookings.reschedule(booking_id, slot_id)
    record_event(
        booking_id, actor_id, "rescheduled", booking["slot_id"], slot_id, reason
    )


def cancel(booking_id, form, actor_id):
    booking = shared.booking(booking_id)
    if not booking or booking["status"] != "booked":
        raise ValidationError("Only bookings awaiting evaluation can be cancelled.")
    reason = form.required("reason", limit=1000)
    shared.update_booking_status(booking_id, "cancelled")
    record_event(
        booking_id,
        actor_id,
        "cancelled by administrator",
        booking["slot_id"],
        reason=reason,
    )
