from config.db import query
from models.shared import BOOKING_SELECT, SLOT_SELECT

OPEN_SLOTS = (
    SLOT_SELECT
    + """ JOIN users examiner ON examiner.id=s.examiner_id
    WHERE s.status='available' AND e.status='booking_open' AND c.status='active'
    AND examiner.status='active' AND e.booking_start<=? AND e.booking_end>=? AND s.start_at>?
    AND s.capacity>(SELECT COUNT(*) FROM bookings b WHERE b.slot_id=s.id AND b.status!='cancelled')
    AND NOT EXISTS (SELECT 1 FROM bookings own WHERE own.exam_id=e.id AND own.student_id=?
                    AND own.status IN ('booked','completed'))"""
)


def schedule(student_id):
    return query(
        BOOKING_SELECT
        + " WHERE b.student_id=? AND b.status='booked' ORDER BY s.start_at",
        (student_id,),
    )


def recent_results(student_id):
    return query(
        BOOKING_SELECT
        + " WHERE b.student_id=? AND e.results_published=1 AND v.id IS NOT NULL ORDER BY v.submitted_at DESC LIMIT 5",
        (student_id,),
    )


def availability(student_id, current_time):
    args = (current_time, current_time, current_time, student_id)
    totals = query(
        f"""SELECT COUNT(DISTINCT exam_id) AS examinations, COUNT(*) AS slots,
                      COALESCE(SUM(capacity-occupied),0) AS seats FROM ({OPEN_SLOTS})""",
        args,
        one=True,
    )
    preview = query(OPEN_SLOTS + " ORDER BY s.start_at LIMIT 5", args)
    return totals, preview
