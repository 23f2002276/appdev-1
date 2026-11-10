from config.db import get_db, query
from models.shared import BOOKING_SELECT, SLOT_SELECT


def search(term, status):
    sql = (
        BOOKING_SELECT
        + " WHERE (u.name LIKE ? OR e.name LIKE ? OR CAST(b.id AS TEXT)=? OR CAST(b.student_id AS TEXT)=?)"
    )
    args = [f"%{term}%", f"%{term}%", term, term]
    if status in ("booked", "cancelled", "completed"):
        sql += " AND b.status=?"
        args.append(status)
    return query(sql + " ORDER BY b.booked_at DESC", args)


def replacement_slots(exam_id, old_slot_id, current_time):
    return query(
        SLOT_SELECT
        + " WHERE s.exam_id=? AND s.id!=? AND s.status!='cancelled' AND s.start_at>? ORDER BY s.start_at",
        (exam_id, old_slot_id, current_time),
    )


def reschedule(booking_id, slot_id):
    get_db().execute("UPDATE bookings SET slot_id=? WHERE id=?", (slot_id, booking_id))
