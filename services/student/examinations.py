from models import shared
from models.student import bookings, examinations
from services.shared import require_record


def catalogue(student_id, search="", course="", exam_type=""):
    return {
        "exams": examinations.search(student_id, search, course, exam_type),
        "courses": examinations.courses(),
        "search": search,
        "course": course,
        "exam_type": exam_type,
    }


def detail(exam_id, student_id):
    exam = require_record(examinations.get(exam_id))
    return {
        "exam": exam,
        "booking": bookings.active(student_id, exam_id),
        "slots": examinations.slots(exam_id),
        "rubrics": shared.rubrics(exam_id),
    }
