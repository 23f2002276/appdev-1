from flask import Blueprint

from web.security import roles

bp = Blueprint("admin", __name__, url_prefix="/admin")


@bp.before_request
@roles("admin")
def authorize():
    pass


from . import bookings, courses, dashboard, examinations, people, rubrics, slots  # noqa: F401
