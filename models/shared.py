"""Queries shared by role-specific models. This module contains no access rules."""

from config.db import get_db, query

EXAM_SELECT = """SELECT e.*, c.name AS course_name, c.code AS course_code, c.status AS course_status
                 FROM examinations e JOIN courses c ON c.id=e.course_id"""
SLOT_SELECT = """SELECT s.*, e.name AS exam_name, e.booking_end, e.status AS exam_status,
                e.booking_start, e.course_id, e.booking_start AS exam_booking_start,
                e.booking_end AS exam_booking_end, c.code AS course_code, u.name AS examiner_name,
                (SELECT COUNT(*) FROM bookings b WHERE b.slot_id=s.id AND b.status!='cancelled') AS occupied
                FROM slots s JOIN examinations e ON e.id=s.exam_id
                JOIN courses c ON c.id=e.course_id JOIN users u ON u.id=s.examiner_id"""
BOOKING_SELECT = """SELECT b.*, s.start_at, s.end_at, s.location, s.examiner_id,
                   e.name AS exam_name, e.max_marks, e.booking_end, e.results_published,
                   e.status AS exam_status, c.code AS course_code,
                   u.name AS student_name, u.email AS student_email, x.name AS examiner_name,
                   v.total, v.remarks, v.id AS evaluation_id
                   FROM bookings b JOIN slots s ON s.id=b.slot_id
                   JOIN examinations e ON e.id=b.exam_id JOIN courses c ON c.id=e.course_id
                   JOIN users u ON u.id=b.student_id JOIN users x ON x.id=s.examiner_id
                   LEFT JOIN evaluations v ON v.booking_id=b.id"""


def examination(exam_id):
    return query(EXAM_SELECT + " WHERE e.id=?", (exam_id,), one=True)


def slot(slot_id):
    return query(SLOT_SELECT + " WHERE s.id=?", (slot_id,), one=True)


def booking(booking_id):
    return query(BOOKING_SELECT + " WHERE b.id=?", (booking_id,), one=True)


def rubrics(exam_id):
    return query("SELECT * FROM rubrics WHERE exam_id=? ORDER BY id", (exam_id,))


def has_evaluations(exam_id):
    return query(
        "SELECT v.id FROM evaluations v JOIN bookings b ON b.id=v.booking_id WHERE b.exam_id=?",
        (exam_id,),
        one=True,
    )


def has_slot_bookings(slot_id, status=None):
    sql = "SELECT id FROM bookings WHERE slot_id=? AND "
    return query(
        sql + ("status=?" if status else "status!='cancelled'"),
        (slot_id, status) if status else (slot_id,),
        one=True,
    )


def update_booking_status(booking_id, status):
    get_db().execute("UPDATE bookings SET status=? WHERE id=?", (status, booking_id))


def add_event(booking_id, actor_id, action, old_slot, new_slot, reason, created_at):
    get_db().execute(
        """INSERT INTO booking_events(booking_id,actor_id,action,old_slot_id,new_slot_id,reason,created_at)
                        VALUES(?,?,?,?,?,?,?)""",
        (booking_id, actor_id, action, old_slot, new_slot, reason, created_at),
    )


def booking_events(booking_id):
    return query(
        """SELECT h.*, u.name AS actor_name FROM booking_events h JOIN users u ON u.id=h.actor_id
                    WHERE h.booking_id=? ORDER BY h.id""",
        (booking_id,),
    )


def evaluation_scores(evaluation_id):
    return query(
        """SELECT r.*, s.marks FROM scores s JOIN rubrics r ON r.id=s.rubric_id
                    WHERE s.evaluation_id=? ORDER BY r.id""",
        (evaluation_id,),
    )


def active_course(course_id):
    return query(
        "SELECT id FROM courses WHERE id=? AND status='active'", (course_id,), one=True
    )


def examiner_overlap(examiner_id, start, end, exclude_id=0):
    return query(
        """SELECT id FROM slots WHERE examiner_id=? AND status!='cancelled'
                    AND start_at < ? AND end_at > ? AND id!=?""",
        (examiner_id, end, start, exclude_id),
        one=True,
    )


def student_overlap(student_id, start, end, exclude_booking=0):
    return query(
        """SELECT b.id FROM bookings b JOIN slots s ON s.id=b.slot_id
                    WHERE b.student_id=? AND b.status!='cancelled' AND b.id!=?
                    AND s.start_at < ? AND s.end_at > ?""",
        (student_id, exclude_booking, end, start),
        one=True,
    )
