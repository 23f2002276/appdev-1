from config.db import get_db, query
from models.shared import SLOT_SELECT


def search(term):
    return query(
        SLOT_SELECT
        + " WHERE e.name LIKE ? OR u.name LIKE ? OR CAST(s.id AS TEXT)=? ORDER BY s.start_at DESC",
        (f"%{term}%", f"%{term}%", term),
    )


def reassign(slot_id, exam_id, examiner_id):
    get_db().execute(
        "INSERT OR IGNORE INTO assignments(exam_id,examiner_id) VALUES(?,?)",
        (exam_id, examiner_id),
    )
    get_db().execute(
        "UPDATE slots SET examiner_id=? WHERE id=?", (examiner_id, slot_id)
    )


def booked_students(slot_id):
    return query(
        "SELECT id FROM bookings WHERE slot_id=? AND status='booked'", (slot_id,)
    )
