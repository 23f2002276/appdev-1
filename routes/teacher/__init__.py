"""Teacher routes retain the public Examiner role and URL names."""

from flask import Blueprint

from web.security import roles

bp = Blueprint("examiner", __name__, url_prefix="/examiner")


@bp.before_request
@roles("examiner")
def authorize():
    pass


from . import dashboard, evaluations, examinations, slots  # noqa: F401
