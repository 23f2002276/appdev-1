from datetime import datetime

from config.errors import ValidationError
from config.utils import now_string
from models import shared
from models.teacher import slots
from services.shared import require_record, slot_editable, window_open
from services.teacher.examinations import assigned_exam


def form_data(examiner_id, exam_id=None, slot_id=None):
    slot = require_record(slots.get_owned(slot_id, examiner_id)) if slot_id else None
    if slot:
        exam_id = slot["exam_id"]
    exam = assigned_exam(exam_id, examiner_id)
    if slot:
        if not slot_editable(exam) or slot["status"] == "cancelled":
            raise ValidationError(
                "Slots can only be changed before student booking starts."
            )
        if shared.has_slot_bookings(slot_id):
            raise ValidationError("A slot with bookings cannot be edited.")
    elif not window_open(exam, "slot"):
        raise ValidationError("The slot creation period is closed.")
    return {"exam": exam, "slot": slot}


def save(examiner_id, form, exam_id=None, slot_id=None):
    context = form_data(examiner_id, exam_id, slot_id)
    exam = context["exam"]
    start, end = form.timestamp("start_at"), form.timestamp("end_at")
    if start <= max(now_string(), exam["booking_end"]) or end <= start:
        raise ValidationError(
            "Slots must start in the future, after the booking deadline, and end after they start."
        )
    if (
        datetime.fromisoformat(end) - datetime.fromisoformat(start)
    ).total_seconds() != exam["duration"] * 60:
        raise ValidationError(f"The slot must last exactly {exam['duration']} minutes.")
    if shared.examiner_overlap(examiner_id, start, end, slot_id or 0):
        raise ValidationError(
            "You already have an overlapping slot, including slots in other examinations."
        )
    capacity = form.number("capacity", "Capacity", 1, 1000, integer=True)
    location = form.required("location", limit=150)
    slots.save(exam["id"], examiner_id, start, end, capacity, location, slot_id)
    return exam["id"]


def delete(slot_id, examiner_id):
    slot = require_record(slots.get_owned(slot_id, examiner_id))
    exam = assigned_exam(slot["exam_id"], examiner_id)
    if not slot_editable(exam) or shared.has_slot_bookings(slot_id):
        raise ValidationError(
            "Slots can only be removed before booking starts and while they have no active bookings."
        )
    slots.cancel(slot_id)
    return exam["id"]
