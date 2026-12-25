
from werkzeug.security import generate_password_hash

from flask import (
    Blueprint, render_template, request,
    redirect, url_for, flash, abort
)
from flask_login import login_required, current_user

from app import db
from app.models import User, Event, CheckerAssignment


bp = Blueprint("checkers", __name__, url_prefix="/checkers")


def organizer_required():
    if current_user.role != "organizer":
        abort(403)


@bp.route("/", methods=["GET", "POST"])
@login_required
def index():

    organizer_required()

    events = Event.query.filter_by(
        created_by=current_user.id
    ).order_by(Event.created_at.desc()).all()

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        event_id = request.form.get("event_id", type=int)

        if not name or not email or not password or not event_id:
            flash("Please complete all fields.", "danger")
            return redirect(url_for("checkers.index"))

        if len(password) < 8:
            flash("Password must contain at least 8 characters.", "danger")
            return redirect(url_for("checkers.index"))

        event = Event.query.filter_by(
            id=event_id,
            created_by=current_user.id
        ).first()

        if not event:
            abort(403)

        existing_user = User.query.filter_by(email=email).first()

        if existing_user:
            flash("An account with this email already exists.", "warning")
            return redirect(url_for("checkers.index"))

        checker = User(
            name=name,
            email=email,
            password_hash=generate_password_hash(password),
            role="volunteer_checker"
        )

        db.session.add(checker)
        db.session.flush()

        assignment = CheckerAssignment(
            checker_id=checker.id,
            event_id=event.id,
            assigned_by=current_user.id
        )

        db.session.add(assignment)
        db.session.commit()

        flash("Volunteer Checker account created and assigned successfully!", "success")
        return redirect(url_for("checkers.index"))

    assignments = (
        CheckerAssignment.query
        .join(Event)
        .filter(Event.created_by == current_user.id)
        .order_by(CheckerAssignment.assigned_at.desc())
        .all()
    )

    return render_template(
        "checkers.html",
        events=events,
        assignments=assignments
    )
