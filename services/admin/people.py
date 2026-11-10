from werkzeug.exceptions import NotFound

from config.errors import ValidationError
from config.utils import now_string
from models import accounts
from models.admin import people


def listing(search, role):
    return {"people": people.search(search, role), "search": search, "role": role}


def add_examiner(form):
    name, email, phone, department = form.account()
    accounts.create(
        "examiner",
        name,
        email,
        form.password_hash(),
        phone,
        department,
        "active",
        now_string(),
    )


def set_status(user_id, status):
    user = accounts.by_id(user_id)
    if not user or user["role"] == "admin":
        raise NotFound()
    if status not in ("active", "inactive"):
        raise ValidationError("Choose an active or inactive account status.")
    people.set_status(user_id, status)
    return user["role"]
