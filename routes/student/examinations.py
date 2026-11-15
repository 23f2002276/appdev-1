from flask import g, render_template, request

from routes.student import bp
from services.student import examinations as service
from web.security import roles


@bp.get("/examinations")
@roles("student")
def examinations():
    return render_template(
        "student/examinations.html",
        **service.catalogue(
            g.user["id"],
            request.args.get("q", "").strip(),
            request.args.get("course", ""),
            request.args.get("type", ""),
        ),
    )


@bp.get("/examinations/<int:exam_id>")
@roles("student")
def exam_detail(exam_id):
    return render_template(
        "student/exam_detail.html", **service.detail(exam_id, g.user["id"])
    )
