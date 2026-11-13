from config.db import query
from models.shared import EXAM_SELECT


def assigned(examiner_id):
    return query(
        EXAM_SELECT
        + " JOIN assignments a ON a.exam_id=e.id WHERE a.examiner_id=? ORDER BY e.booking_end DESC",
        (examiner_id,),
    )


def get_assigned(exam_id, examiner_id):
    return query(
        EXAM_SELECT
        + " JOIN assignments a ON a.exam_id=e.id WHERE e.id=? AND a.examiner_id=?",
        (exam_id, examiner_id),
        one=True,
    )
