from config.errors import ValidationError
from config.utils import now_string
from models import accounts, shared
from models.admin import slots
from services.shared import record_event, require_record


def listing(search):
    return {"slots": slots.search(search), "search": search}


def form_data(slot_id):
    return {
        "slot": require_record(shared.slot(slot_id)),
        "examiners": accounts.examiners(active_only=True),
    }


def reassign(slot_id, form, actor_id):
    slot = require_record(shared.slot(slot_id))
    examiner_id = form.number("examiner_id", "Examiner", 1, integer=True)
    if slot["status"] == "cancelled" or slot["end_at"] <= now_string():
        raise ValidationError("Only active, unfinished slots may be reassigned.")
    if shared.has_slot_bookings(slot_id, "completed"):
        raise ValidationError("Evaluated slots retain their original examiner.")
    examiner = accounts.by_id(examiner_id)
    if not examiner or examiner["role"] != "examiner" or examiner["status"] != "active":
        raise ValidationError("Choose an approved, active examiner.")
    if shared.examiner_overlap(examiner_id, slot["start_at"], slot["end_at"], slot_id):
        raise ValidationError("The examiner already has an overlapping slot.")
    reason = form.required("reason", limit=1000)
    slots.reassign(slot_id, slot["exam_id"], examiner_id)
    for booking in slots.booked_students(slot_id):
        record_event(
            booking["id"],
            actor_id,
            "examiner changed",
            slot_id,
            slot_id,
            f"Examiner #{slot['examiner_id']} → #{examiner_id}. {reason}",
        )
