from datetime import datetime

from config.errors import ValidationError
from config.utils import now_string
from models import accounts, shared
from models.admin import courses, examinations
from services.shared import examination


def listing(search):
    return {"exams": examinations.search(search), "search": search}


def form_data(exam_id=None):
    exam = examination(exam_id) if exam_id else None
    return {
        "exam": exam,
        "courses": courses.list_editable(),
        "examiners": accounts.examiners(),
        "assigned": [r["examiner_id"] for r in examinations.assignments(exam_id)]
        if exam
        else [],
    }


def detail(exam_id):
    exam = examination(exam_id)
    rubrics = shared.rubrics(exam_id)
    return {
        "exam": exam,
        "rubrics": rubrics,
        "weight": sum(r["weight"] for r in rubrics),
        "locked": shared.has_evaluations(exam_id),
        "examiners": examinations.assigned_examiners(exam_id),
        "slots": examinations.slots(exam_id),
    }


def save(form, exam_id=None):
    exam = examination(exam_id) if exam_id else None
    if exam and exam["status"] == "archived":
        raise ValidationError("Archived examinations cannot be edited.")
    course_id = form.number("course_id", "Course", minimum=1, integer=True)
    course = courses.get(course_id)
    if not course or course["status"] == "archived":
        raise ValidationError("Choose an existing course.")
    name = form.required("name", limit=150)
    exam_type = form.get("exam_type")
    if exam_type not in ("Viva", "Practical", "Project Demo", "Assessment"):
        raise ValidationError("Choose a valid examination type.")
    duration = form.number("duration", "Duration", 1, 1440, integer=True)
    max_marks = form.number("max_marks", "Maximum marks", 0.01, 10000)
    dates = [
        form.timestamp(key)
        for key in ("slot_start", "slot_end", "booking_start", "booking_end")
    ]
    if not dates[0] <= dates[1] < dates[2] <= dates[3]:
        raise ValidationError(
            "Slot creation must finish before booking starts. Each period needs a valid start and end."
        )
    selected = {str(uid) for uid in form.getlist("examiner_ids")}
    valid = {str(user["id"]) for user in accounts.examiners(active_only=True)}
    previous = (
        {str(row["examiner_id"]) for row in examinations.assignments(exam_id)}
        if exam
        else set()
    )
    if not selected <= valid | previous:
        raise ValidationError("Only approved, active examiners can be assigned.")
    if exam:
        for slot in examinations.active_slots(exam_id):
            if str(slot["examiner_id"]) not in selected:
                raise ValidationError(
                    "Reassign existing slots before removing an examiner."
                )
            if slot["start_at"] <= dates[3]:
                raise ValidationError(
                    "Booking must end before every examination slot begins."
                )
            if (
                datetime.fromisoformat(slot["end_at"])
                - datetime.fromisoformat(slot["start_at"])
            ).total_seconds() != duration * 60:
                raise ValidationError("Duration must match existing slots.")
        if shared.has_evaluations(exam_id) and max_marks != exam["max_marks"]:
            raise ValidationError(
                "Maximum marks cannot change after an evaluation is submitted."
            )
    values = (
        course_id,
        name,
        exam_type,
        duration,
        max_marks,
        *dates,
        form.get("description")[:2000],
    )
    return examinations.save(values, selected, exam_id)


def set_state(exam_id, state):
    exam = examination(exam_id)
    if (
        state not in ("draft", "slot_creation", "booking_open", "closed", "completed")
        or exam["status"] == "archived"
    ):
        raise ValidationError("Invalid examination phase.")
    if state == "completed" and examinations.has_pending_bookings(exam_id):
        raise ValidationError(
            "Finish all pending evaluations before completing this examination."
        )
    examinations.set_state(exam_id, state)


def archive(exam_id):
    examination(exam_id)
    if examinations.has_pending_bookings(exam_id):
        raise ValidationError(
            "Complete or cancel active bookings before removing this examination."
        )
    examinations.archive(exam_id, now_string())


def publish(exam_id, value):
    examination(exam_id)
    if not shared.has_evaluations(exam_id):
        raise ValidationError("There are no submitted evaluations to publish.")
    if value not in ("0", "1"):
        raise ValidationError("Invalid publication setting.")
    examinations.publish(exam_id, int(value))
