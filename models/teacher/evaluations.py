from config.db import get_db, query
from models.shared import BOOKING_SELECT


def students(examiner_id):
    return query(
        BOOKING_SELECT + " WHERE s.examiner_id=? ORDER BY s.start_at DESC, u.name",
        (examiner_id,),
    )


def get_owned_booking(booking_id, examiner_id):
    return query(
        BOOKING_SELECT + " WHERE b.id=? AND s.examiner_id=?",
        (booking_id, examiner_id),
        one=True,
    )


def create(booking_id, examiner_id, total, remarks, submitted_at, marks):
    db = get_db()
    evaluation_id = db.execute(
        "INSERT INTO evaluations(booking_id,examiner_id,total,remarks,submitted_at) VALUES(?,?,?,?,?)",
        (booking_id, examiner_id, total, remarks, submitted_at),
    ).lastrowid
    db.executemany(
        "INSERT INTO scores(evaluation_id,rubric_id,marks) VALUES(?,?,?)",
        [(evaluation_id, rid, mark) for rid, mark in marks],
    )
