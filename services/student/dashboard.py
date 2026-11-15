from config.utils import now_string
from models.student import dashboard


def overview(student_id):
    availability, open_slots = dashboard.availability(student_id, now_string())
    return {
        "bookings": dashboard.schedule(student_id),
        "results": dashboard.recent_results(student_id),
        "available": availability["examinations"],
        "seats": availability["seats"],
        "slot_count": availability["slots"],
        "open_slots": open_slots,
    }
