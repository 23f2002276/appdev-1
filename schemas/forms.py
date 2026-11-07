import re
from datetime import datetime
from math import isfinite

from werkzeug.security import generate_password_hash

from config.errors import ValidationError


class Form:
    """Validate submitted values without depending on an HTTP request."""

    def __init__(self, values):
        self.values = values

    def get(self, name, default=""):
        return self.values.get(name, default)

    def getlist(self, name):
        if hasattr(self.values, "getlist"):
            return self.values.getlist(name)
        value = self.values.get(name, [])
        return value if isinstance(value, (list, tuple)) else [value]

    def required(self, name, label=None, limit=255):
        value = self.get(name).strip()
        if not value or len(value) > limit:
            raise ValidationError(
                f"{label or name.replace('_', ' ').capitalize()} is required, up to {limit} characters."
            )
        return value

    def number(self, name, label=None, minimum=0, maximum=100000, integer=False):
        try:
            value = int(self.get(name)) if integer else float(self.get(name))
        except (ValueError, TypeError):
            raise ValidationError(f"{label or name} must be a number.") from None
        if not isfinite(value) or not minimum <= value <= maximum:
            raise ValidationError(
                f"{label or name} must be between {minimum} and {maximum}."
            )
        return value

    def timestamp(self, name):
        try:
            value = datetime.fromisoformat(self.get(name))
            if value.tzinfo is not None:
                raise ValueError
            return value.isoformat(timespec="seconds")
        except ValueError:
            raise ValidationError(
                f"Enter a valid local date and time for {name.replace('_', ' ')}."
            ) from None

    def account(self):
        name = self.required("name", limit=100)
        email = self.required("email", limit=254).lower()
        if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", email):
            raise ValidationError("Enter a valid email address.")
        return (
            name,
            email,
            self.get("phone").strip()[:40],
            self.get("department").strip()[:100],
        )

    def password_hash(self):
        password = self.get("password")
        if not 8 <= len(password) <= 128:
            raise ValidationError("Use a password between 8 and 128 characters.")
        return generate_password_hash(password)
