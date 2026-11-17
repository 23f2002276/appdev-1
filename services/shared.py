from werkzeug.exceptions import NotFound

from config.errors import ValidationError
from config.utils import now_string
from models import accounts, shared


def require_record(record):
    if record is None:
        raise NotFound()
    return record


def examination(exam_id):
    return require_record(shared.examination(exam_id))


def window_open(exam, kind):
    expected = "slot_creation" if kind == "slot" else "booking_open"
    current_time = now_string()
    return (
        exam["status"] == expected
        and exam[f"{kind}_start"] <= current_time <= exam[f"{kind}_end"]
        and shared.active_course(exam["course_id"]) is not None
    )


def slot_editable(exam):
    return (
        exam["status"] not in ("archived", "completed")
        and now_string() < exam["booking_start"]
    )


def slot_state(slot):
    if slot["status"] == "cancelled":
        return "cancelled"
    if slot["end_at"] <= now_string():
        return "completed"
    if slot["occupied"] >= slot["capacity"]:
        return "full"
    return "available"


def validate_target(slot, student_id, exclude_booking=0):
    if slot["status"] == "cancelled" or slot["start_at"] <= now_string():
        raise ValidationError("Choose an available future slot.")
    if slot["occupied"] >= slot["capacity"]:
        raise ValidationError("This slot is full. Choose another slot.")
    examiner = accounts.by_id(slot["examiner_id"])
    if not examiner or examiner["status"] != "active":
        raise ValidationError("This examiner is inactive. Contact the administrator.")
    if shared.student_overlap(
        student_id, slot["start_at"], slot["end_at"], exclude_booking
    ):
        raise ValidationError(
            "This slot overlaps another examination in the student schedule."
        )


def record_event(booking_id, actor_id, action, old_slot=None, new_slot=None, reason=""):
    shared.add_event(
        booking_id, actor_id, action, old_slot, new_slot, reason, now_string()
    )


def booking_detail(booking_id, user):
    booking = require_record(shared.booking(booking_id))
    if user["role"] == "student" and booking["student_id"] != user["id"]:
        raise NotFound()
    if user["role"] == "examiner" and booking["examiner_id"] != user["id"]:
        raise NotFound()
    show_results = booking["evaluation_id"] and (
        user["role"] != "student" or booking["results_published"]
    )
    return {
        "booking": booking,
        "scores": shared.evaluation_scores(booking["evaluation_id"])
        if show_results
        else [],
        "events": shared.booking_events(booking_id),
        "show_results": show_results,
    }
