from flask import Blueprint

bp = Blueprint("student", __name__, url_prefix="/student")

from . import bookings, dashboard, examinations  # noqa: F401
