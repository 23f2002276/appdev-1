from models import shared
from models.teacher import examinations, slots
from services.shared import require_record, slot_editable


def assigned_exam(exam_id, examiner_id):
    return require_record(examinations.get_assigned(exam_id, examiner_id))


def detail(exam_id, examiner_id):
    exam = assigned_exam(exam_id, examiner_id)
    return {
        "exam": exam,
        "rubrics": shared.rubrics(exam_id),
        "slots": slots.list_owned(examiner_id, exam_id),
        "can_edit": slot_editable(exam),
    }
