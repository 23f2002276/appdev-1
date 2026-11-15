from config.db import query
from models.shared import EXAM_SELECT, SLOT_SELECT

VISIBLE = "e.status NOT IN ('draft','slot_creation','archived') AND c.status='active'"


def search(student_id, term, course="", exam_type=""):
    sql = (
        EXAM_SELECT
        + f""" WHERE {VISIBLE}
        AND (e.name LIKE ? OR c.code LIKE ? OR c.name LIKE ? OR CAST(e.id AS TEXT)=?)
        AND NOT EXISTS (SELECT 1 FROM bookings own WHERE own.exam_id=e.id
                        AND own.student_id=? AND own.status IN ('booked','completed'))"""
    )
    args = [f"%{term}%", f"%{term}%", f"%{term}%", term, student_id]
    if course:
        sql += " AND CAST(e.course_id AS TEXT)=?"
        args.append(course)
    if exam_type:
        sql += " AND e.exam_type=?"
        args.append(exam_type)
    return query(sql + " ORDER BY e.booking_end", args)


def get(exam_id):
    return query(EXAM_SELECT + f" WHERE e.id=? AND {VISIBLE}", (exam_id,), one=True)


def courses():
    return query("SELECT * FROM courses WHERE status='active' ORDER BY code")


def slots(exam_id):
    return query(
        SLOT_SELECT
        + " JOIN users examiner ON examiner.id=s.examiner_id WHERE s.exam_id=? AND s.status!='cancelled' AND examiner.status='active' ORDER BY s.start_at",
        (exam_id,),
    )
