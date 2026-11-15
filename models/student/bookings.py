from config.db import get_db, query
from models.shared import BOOKING_SELECT


def active(student_id, exam_id):
    return query(
        "SELECT * FROM bookings WHERE student_id=? AND exam_id=? AND status!='cancelled'",
        (student_id, exam_id),
        one=True,
    )


def create(student_id, exam_id, slot_id, booked_at):
    return (
        get_db()
        .execute(
            "INSERT INTO bookings(student_id,exam_id,slot_id,booked_at) VALUES(?,?,?,?)",
            (student_id, exam_id, slot_id, booked_at),
        )
        .lastrowid
    )


def history(student_id):
    return query(
        BOOKING_SELECT + " WHERE b.student_id=? ORDER BY b.booked_at DESC, b.id DESC",
        (student_id,),
    )
