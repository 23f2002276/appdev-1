from config.errors import ValidationError
from models import shared
from models.admin import rubrics
from services.shared import examination, require_record


def check_unlocked(exam):
    if exam["status"] == "archived" or shared.has_evaluations(exam["id"]):
        raise ValidationError(
            "Rubrics are locked after the first submitted evaluation or archival."
        )


def form_data(exam_id, rubric_id=None):
    exam = examination(exam_id)
    rubric = require_record(rubrics.get(exam_id, rubric_id)) if rubric_id else None
    check_unlocked(exam)
    return {"exam": exam, "rubric": rubric}


def save(exam_id, form, rubric_id=None):
    form_data(exam_id, rubric_id)
    values = (
        form.required("name", "Criterion name", 120),
        form.number("max_marks", "Maximum marks", 0.01, 10000),
        form.number("weight", "Weight", 0.01, 100),
        form.get("description")[:2000],
    )
    if rubrics.other_weight(exam_id, rubric_id) + values[2] > 100.000001:
        raise ValidationError("Rubric weights cannot exceed 100%.")
    rubrics.save(exam_id, values, rubric_id)


def delete(exam_id, rubric_id):
    check_unlocked(examination(exam_id))
    rubrics.delete(exam_id, rubric_id)
