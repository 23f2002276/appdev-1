from werkzeug.security import check_password_hash

from config.errors import ValidationError
from config.utils import now_string
from models import accounts


class LoginError(ValueError):
    def __init__(self, message, category="danger"):
        super().__init__(message)
        self.category = category


def authenticate(email, password):
    user = accounts.by_email(email.strip())
    if not user or not check_password_hash(user["password_hash"], password):
        raise LoginError("Email or password is incorrect.")
    if user["status"] != "active":
        raise LoginError(
            "Your account is awaiting administrator approval."
            if user["status"] == "pending"
            else "Your account has been deactivated. Contact the administrator.",
            "warning",
        )
    return user


def register(form):
    role = form.get("role")
    if role not in ("student", "examiner"):
        raise ValidationError("Choose student or examiner registration.")
    name, email, phone, department = form.account()
    accounts.create(
        role,
        name,
        email,
        form.password_hash(),
        phone,
        department,
        "pending" if role == "examiner" else "active",
        now_string(),
    )
    return role


def update_profile(user, form):
    name, email, phone, department = form.account()
    if form.get("password"):
        if not check_password_hash(user["password_hash"], form.get("current_password")):
            raise ValidationError("Current password is incorrect.")
        accounts.update_password(user["id"], form.password_hash())
    accounts.update(user["id"], name, email, phone, department)
