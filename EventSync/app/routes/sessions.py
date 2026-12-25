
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
from app.models import Event, Session

bp = Blueprint("sessions", __name__, url_prefix="/sessions")


# ==========================================
# ORGANIZER ACCESS CONTROL
# ==========================================

def organizer_required():

    if current_user.role != "organizer":
        abort(403)


# ==========================================
# COMMON SESSIONS PAGE
# Shows sessions created by this organizer
# ==========================================

@bp.route("/")
@login_required
def all_sessions():

    organizer_required()

    sessions = (
        Session.query
        .join(Event)
        .filter(Event.created_by == current_user.id)
        .order_by(Session.start_time.asc())
        .all()
    )

    return render_template(
        "sessions_overview.html",
        sessions=sessions,
        now=datetime.now()
    )


# ==========================================
# VIEW SESSIONS FOR A SPECIFIC EVENT
# ==========================================

@bp.route("/event/<int:event_id>")
@login_required
def index(event_id):

    organizer_required()

    event = db.get_or_404(Event, event_id)

    if event.created_by != current_user.id:
        abort(403)

    sessions = (
        Session.query
        .filter_by(event_id=event.id)
        .order_by(Session.start_time.asc())
        .all()
    )

    return render_template(
        "sessions.html",
        event=event,
        sessions=sessions
    )


# ==========================================
# CREATE SESSION
# ==========================================

@bp.route("/create/<int:event_id>", methods=["GET", "POST"])
@login_required
def create(event_id):

    organizer_required()

    event = db.get_or_404(Event, event_id)

    if event.created_by != current_user.id:
        abort(403)

    if request.method == "POST":
        try:
            title = request.form.get("title", "").strip()

            start_time = datetime.fromisoformat(
                request.form["start_time"]
            )

            end_time = datetime.fromisoformat(
                request.form["end_time"]
            )

            capacity = int(request.form["capacity"])

            if not title:
                raise ValueError

            if end_time <= start_time:
                raise ValueError

            if capacity <= 0:
                raise ValueError

            if (
                start_time < event.start_date
                or end_time > event.end_date
            ):
                raise ValueError

            session = Session(
                event_id=event.id,
                title=title,
                start_time=start_time,
                end_time=end_time,
                capacity=capacity
            )

            db.session.add(session)
            db.session.commit()

            flash("Session created successfully!", "success")

            return redirect(
                url_for("sessions.index", event_id=event.id)
            )

        except (ValueError, KeyError):
            db.session.rollback()

            flash(
                "Enter valid session details. Check the dates and capacity.",
                "danger"
            )

    return render_template(
        "session_form.html",
        event=event,
        session=None
    )


# ==========================================
# EDIT SESSION
# ==========================================

@bp.route("/edit/<int:session_id>", methods=["GET", "POST"])
@login_required
def edit(session_id):

    organizer_required()

    session = db.get_or_404(Session, session_id)
    event = session.event

    if event.created_by != current_user.id:
        abort(403)

    if request.method == "POST":
        try:
            title = request.form.get("title", "").strip()

            start_time = datetime.fromisoformat(
                request.form["start_time"]
            )

            end_time = datetime.fromisoformat(
                request.form["end_time"]
            )

            capacity = int(request.form["capacity"])

            if (
                not title
                or end_time <= start_time
                or capacity <= 0
                or start_time < event.start_date
                or end_time > event.end_date
            ):
                raise ValueError

            session.title = title
            session.start_time = start_time
            session.end_time = end_time
            session.capacity = capacity

            db.session.commit()

            flash("Session updated successfully!", "success")

            return redirect(
                url_for("sessions.index", event_id=event.id)
            )

        except (ValueError, KeyError):
            db.session.rollback()

            flash(
                "Please enter valid session details.",
                "danger"
            )

    return render_template(
        "session_form.html",
        event=event,
        session=session
    )


# ==========================================
# DELETE SESSION
# ==========================================

@bp.route("/delete/<int:session_id>", methods=["POST"])
@login_required
def delete(session_id):

    organizer_required()

    session = db.get_or_404(Session, session_id)
    event = session.event

    if event.created_by != current_user.id:
        abort(403)

    if session.checkins:
        flash(
            "This session has check-in records and cannot be deleted.",
            "warning"
        )

        return redirect(
            url_for("sessions.index", event_id=event.id)
        )

    db.session.delete(session)
    db.session.commit()

    flash("Session deleted successfully!", "success")

    return redirect(
        url_for("sessions.index", event_id=event.id)
    )
