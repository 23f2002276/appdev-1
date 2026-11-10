from models.admin import dashboard


def overview():
    return {
        "stats": dashboard.counts(),
        "pending": dashboard.pending_examiners(),
        "exams": dashboard.recent_examinations(),
    }
