from config.db import get_db, query
from models.shared import SLOT_SELECT


def list_owned(examiner_id, exam_id=None):
    sql = SLOT_SELECT + " WHERE s.examiner_id=?"
    args = [examiner_id]
    if exam_id is not None:
        sql += " AND s.exam_id=?"
        args.append(exam_id)
    return query(
        sql + (" ORDER BY s.start_at" if exam_id else " ORDER BY s.start_at DESC"), args
    )


def get_owned(slot_id, examiner_id):
    return query(
        "SELECT * FROM slots WHERE id=? AND examiner_id=?",
        (slot_id, examiner_id),
        one=True,
    )


def save(exam_id, examiner_id, start, end, capacity, location, slot_id=None):
    if slot_id:
        get_db().execute(
            "UPDATE slots SET start_at=?,end_at=?,capacity=?,location=? WHERE id=?",
            (start, end, capacity, location, slot_id),
        )
    else:
        get_db().execute(
            "INSERT INTO slots(exam_id,examiner_id,start_at,end_at,capacity,location) VALUES(?,?,?,?,?,?)",
            (exam_id, examiner_id, start, end, capacity, location),
        )


def cancel(slot_id):
    get_db().execute("UPDATE slots SET status='cancelled' WHERE id=?", (slot_id,))
