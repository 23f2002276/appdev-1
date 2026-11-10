from config.db import get_db, query
from models.shared import EXAM_SELECT, SLOT_SELECT


def search(term):
    return query(
        EXAM_SELECT
        + " WHERE e.name LIKE ? OR c.name LIKE ? OR c.code LIKE ? OR CAST(e.id AS TEXT)=? ORDER BY e.id DESC",
        (f"%{term}%", f"%{term}%", f"%{term}%", term),
    )


def assignments(exam_id):
    return query("SELECT examiner_id FROM assignments WHERE exam_id=?", (exam_id,))


def assigned_examiners(exam_id):
    return query(
        "SELECT u.* FROM users u JOIN assignments a ON a.examiner_id=u.id WHERE a.exam_id=?",
        (exam_id,),
    )


def active_slots(exam_id):
    return query(
        "SELECT * FROM slots WHERE exam_id=? AND status!='cancelled'", (exam_id,)
    )


def slots(exam_id):
    return query(SLOT_SELECT + " WHERE s.exam_id=? ORDER BY s.start_at", (exam_id,))


def save(values, examiner_ids, exam_id=None):
    db = get_db()
    if exam_id:
        db.execute(
            """UPDATE examinations SET course_id=?,name=?,exam_type=?,duration=?,max_marks=?,slot_start=?,slot_end=?,
                      booking_start=?,booking_end=?,description=? WHERE id=?""",
            (*values, exam_id),
        )
        db.execute("DELETE FROM assignments WHERE exam_id=?", (exam_id,))
    else:
        exam_id = db.execute(
            """INSERT INTO examinations(course_id,name,exam_type,duration,max_marks,slot_start,slot_end,booking_start,booking_end,description)
                               VALUES(?,?,?,?,?,?,?,?,?,?)""",
            values,
        ).lastrowid
    db.executemany(
        "INSERT INTO assignments(exam_id,examiner_id) VALUES(?,?)",
        [(exam_id, uid) for uid in examiner_ids],
    )
    return exam_id


def has_pending_bookings(exam_id):
    return query(
        "SELECT id FROM bookings WHERE exam_id=? AND status='booked'",
        (exam_id,),
        one=True,
    )


def set_state(exam_id, state):
    get_db().execute("UPDATE examinations SET status=? WHERE id=?", (state, exam_id))


def archive(exam_id, current_time):
    set_state(exam_id, "archived")
    get_db().execute(
        "UPDATE slots SET status='cancelled' WHERE exam_id=? AND start_at>?",
        (exam_id, current_time),
    )


def publish(exam_id, value):
    get_db().execute(
        "UPDATE examinations SET results_published=? WHERE id=?", (value, exam_id)
    )
