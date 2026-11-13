import math

from config.errors import ValidationError
from config.utils import now_string
from models import shared
from models.teacher import evaluations
from services.shared import record_event, require_record


def students(examiner_id):
    return {"bookings": evaluations.students(examiner_id)}


def form_data(booking_id, examiner_id):
    booking = require_record(evaluations.get_owned_booking(booking_id, examiner_id))
    if booking["status"] != "booked" or booking["evaluation_id"]:
        raise ValidationError(
            "Only booked students awaiting evaluation can be evaluated."
        )
    if booking["start_at"] > now_string():
        raise ValidationError("Evaluation opens when the examination slot starts.")
    if booking["exam_status"] == "archived":
        raise ValidationError("Archived examinations cannot be evaluated.")
    rubrics = shared.rubrics(booking["exam_id"])
    if not rubrics or not math.isclose(
        sum(r["weight"] for r in rubrics), 100, abs_tol=0.000001
    ):
        raise ValidationError(
            "The administrator must configure rubric weights totalling 100% before evaluation."
        )
    return {"booking": booking, "rubrics": rubrics}


def submit(booking_id, examiner_id, form):
    context = form_data(booking_id, examiner_id)
    booking, rubrics = context["booking"], context["rubrics"]
    marks = [
        (r["id"], form.number(f"score_{r['id']}", r["name"], 0, r["max_marks"]))
        for r in rubrics
    ]
    total = round(
        sum(
            mark / r["max_marks"] * r["weight"] / 100 * booking["max_marks"]
            for r, (_, mark) in zip(rubrics, marks)
        ),
        2,
    )
    evaluations.create(
        booking_id,
        examiner_id,
        total,
        form.get("remarks").strip()[:4000],
        now_string(),
        marks,
    )
    shared.update_booking_status(booking_id, "completed")
    record_event(
        booking_id,
        examiner_id,
        "evaluation submitted",
        booking["slot_id"],
        booking["slot_id"],
    )
