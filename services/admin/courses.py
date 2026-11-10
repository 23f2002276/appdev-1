from config.errors import ValidationError
from models.admin import courses
from services.shared import require_record


def get(course_id):
    return require_record(courses.get(course_id))


def listing(search):
    return {"courses": courses.search(search), "search": search}


def save(form, course_id=None):
    course = get(course_id) if course_id else None
    if course:
        status = form.get("status")
        if status not in ("active", "inactive"):
            raise ValidationError("Choose a valid course status.")
        if course["status"] == "archived":
            raise ValidationError("Archived courses cannot be edited.")
        courses.update(
            course_id,
            form.required("code", limit=30).upper(),
            form.required("name", limit=120),
            form.get("description")[:2000],
            status,
        )
    else:
        courses.create(
            form.required("code", limit=30).upper(),
            form.required("name", limit=120),
            form.get("description").strip()[:2000],
        )


def archive(course_id):
    get(course_id)
    if courses.has_examinations(course_id):
        raise ValidationError("Archive this course's examinations first.")
    courses.archive(course_id)
