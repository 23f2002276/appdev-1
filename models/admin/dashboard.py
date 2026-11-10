from config.db import query
from models.shared import EXAM_SELECT


def counts():
    stats = {
        table: query(f"SELECT COUNT(*) AS n FROM {table}", one=True)["n"]
        for table in ("courses", "examinations", "slots", "bookings")
    }
    for role in ("examiner", "student"):
        stats[role + "s"] = query(
            "SELECT COUNT(*) AS n FROM users WHERE role=?", (role,), one=True
        )["n"]
    return stats


def pending_examiners():
    return query(
        "SELECT * FROM users WHERE role='examiner' AND status='pending' ORDER BY created_at"
    )


def recent_examinations():
    return query(
        EXAM_SELECT + " WHERE e.status!='archived' ORDER BY e.booking_end DESC LIMIT 6"
    )
