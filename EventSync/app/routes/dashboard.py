
from flask import Blueprint, render_template, abort
from flask_login import login_required, current_user

from app.models import (
    User,
    Event,
    Session,
    Participant,
    Checkin
)

bp = Blueprint("dashboard", __name__, url_prefix="/dashboard")


@bp.route("/")
@login_required
def index():

    user = current_user._get_current_object()

    if not isinstance(user, User):
        abort(403)

    if user.role != "organizer":
        abort(403)

    total_events = Event.query.count()
    total_sessions = Session.query.count()
    total_participants = Participant.query.count()
    total_checkins = Checkin.query.count()

    recent_checkins = (
        Checkin.query
        .order_by(Checkin.checked_in_at.desc())
        .limit(10)
        .all()
    )

    return render_template(
        "dashboard.html",
        total_events=total_events,
        total_sessions=total_sessions,
        total_participants=total_participants,
        total_checkins=total_checkins,
        recent_checkins=recent_checkins
    )
