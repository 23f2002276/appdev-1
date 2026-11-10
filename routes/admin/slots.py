from flask import flash, g, redirect, render_template, request, url_for

from routes.admin import bp
from schemas.forms import Form
from services.admin import slots as service


@bp.get("/slots")
def slots():
    return render_template(
        "admin/slots.html", **service.listing(request.args.get("q", "").strip())
    )


@bp.route("/slots/<int:slot_id>/reassign", methods=["GET", "POST"])
def reassign(slot_id):
    if request.method == "POST":
        service.reassign(slot_id, Form(request.form), g.user["id"])
        flash("Examiner assignment updated.", "success")
        return redirect(url_for("admin.slots"))
    return render_template("admin/reassign.html", **service.form_data(slot_id))
