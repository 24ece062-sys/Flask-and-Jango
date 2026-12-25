
from datetime import datetime

from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    abort
)

from flask_login import login_required, current_user

from app import db
from app.models import Event


bp = Blueprint("events", __name__, url_prefix="/events")


# ORGANIZER ACCESS CONTROL
def organizer_required():
    if current_user.role != "organizer":
        abort(403)


# PUBLIC EVENT LIST
@bp.route("/")
def index():

    events = Event.query.order_by(
        Event.created_at.desc()
    ).all()

    return render_template(
        "events.html",
        events=events
    )


# CREATE EVENT - ORGANIZER ONLY
@bp.route("/create", methods=["GET", "POST"])
@login_required
def create():

    organizer_required()

    if request.method == "POST":
        try:
            event = Event(
                title=request.form.get("title", "").strip(),
                description=request.form.get("description", "").strip(),
                location=request.form.get("location", "").strip(),
                start_date=datetime.fromisoformat(
                    request.form["start_date"]
                ),
                end_date=datetime.fromisoformat(
                    request.form["end_date"]
                ),
                created_by=current_user.id
            )

            if not event.title:
                raise ValueError("Event title is required.")

            if event.end_date <= event.start_date:
                raise ValueError("End date must be after start date.")

            db.session.add(event)
            db.session.commit()

            flash("Event created successfully!", "success")

            return redirect(url_for("events.index"))

        except (ValueError, KeyError):
            db.session.rollback()

            flash(
                "Please enter valid event details and dates.",
                "danger"
            )

    return render_template(
        "event_form.html",
        event=None
    )


# EDIT EVENT - OWNER ORGANIZER ONLY
@bp.route("/edit/<int:event_id>", methods=["GET", "POST"])
@login_required
def edit(event_id):

    organizer_required()

    event = db.get_or_404(Event, event_id)

    if event.created_by != current_user.id:
        abort(403)

    if request.method == "POST":
        try:
            event.title = request.form.get(
                "title", ""
            ).strip()

            event.description = request.form.get(
                "description", ""
            ).strip()

            event.location = request.form.get(
                "location", ""
            ).strip()

            event.start_date = datetime.fromisoformat(
                request.form["start_date"]
            )

            event.end_date = datetime.fromisoformat(
                request.form["end_date"]
            )

            if not event.title or event.end_date <= event.start_date:
                raise ValueError

            db.session.commit()

            flash("Event updated successfully!", "success")

            return redirect(url_for("events.index"))

        except (ValueError, KeyError):
            db.session.rollback()

            flash(
                "Please enter valid event details and dates.",
                "danger"
            )

    return render_template(
        "event_form.html",
        event=event
    )


# DELETE EVENT - OWNER ORGANIZER ONLY
@bp.route("/delete/<int:event_id>", methods=["POST"])
@login_required
def delete(event_id):

    organizer_required()

    event = db.get_or_404(Event, event_id)

    if event.created_by != current_user.id:
        abort(403)

    db.session.delete(event)
    db.session.commit()

    flash("Event deleted successfully!", "success")

    return redirect(url_for("events.index"))
