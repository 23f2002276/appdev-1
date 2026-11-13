from config.db import query


def student_counts(examiner_id):
    return query(
        """SELECT COUNT(*) AS students, COALESCE(SUM(b.status='booked'),0) AS pending
                    FROM bookings b JOIN slots s ON s.id=b.slot_id
                    WHERE s.examiner_id=? AND b.status!='cancelled' """,
        (examiner_id,),
        one=True,
    )
