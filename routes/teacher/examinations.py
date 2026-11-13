from flask import g, render_template

from routes.teacher import bp
from services.teacher import examinations as service


@bp.get("/examinations/<int:exam_id>")
def exam_detail(exam_id):
    return render_template(
        "examiner/exam_detail.html", **service.detail(exam_id, g.user["id"])
    )
