from models.teacher import dashboard, examinations, slots


def overview(examiner_id):
    return {
        "exams": examinations.assigned(examiner_id),
        "slots": slots.list_owned(examiner_id),
        "stats": dashboard.student_counts(examiner_id),
    }
