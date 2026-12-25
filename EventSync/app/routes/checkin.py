
from datetime import datetime

from flask import (
    Blueprint, render_template, request,
    flash, redirect, url_for, abort, jsonify
)
from flask_login import login_required, current_user

from app import db
from app.models import (
    Event,
    Participant,
    Session,
    Checkin,
    AuditEntry,
    CheckerAssignment
)


bp = Blueprint("checkin", __name__, url_prefix="/checkin")

def can_access_event(event):
    if current_user.role == "organizer":
        return event.created_by == current_user.id

    if current_user.role == "volunteer_checker":
        assignment = CheckerAssignment.query.filter_by(
            checker_id=current_user.id,
            event_id=event.id
        ).first()

        return assignment is not None

    return False

# ==========================================
# LIVE ATTENDANCE API
# ==========================================


@bp.route("/live-attendance", methods=["GET"])
@login_required
def live_attendance():

    if current_user.role not in ("organizer", "volunteer_checker"):
        abort(403)

    # ORGANIZER: Get sessions from workshops created by this organizer
    if current_user.role == "organizer":

        sessions_query = (
            Session.query
            .join(Event)
            .filter(
                Event.created_by == current_user.id,
                Session.is_active.is_(True)
            )
        )

    # VOLUNTEER CHECKER: Get sessions from assigned workshops
    elif current_user.role == "volunteer_checker":

        assigned_event_ids = db.session.query(
            CheckerAssignment.event_id
        ).filter_by(
            checker_id=current_user.id
        )

        sessions_query = Session.query.filter(
            Session.event_id.in_(assigned_event_ids),
            Session.is_active.is_(True)
        )

    sessions = sessions_query.order_by(
        Session.start_time.asc()
    ).all()

    attendance_data = []

    total_registered = 0
    total_checked_in = 0

    for session in sessions:

        registered_count = Participant.query.filter_by(
            event_id=session.event_id
        ).count()

        checked_in_count = Checkin.query.filter_by(
            session_id=session.id
        ).count()

        pending_count = max(
            registered_count - checked_in_count, 0
        )

        progress = (
            round((checked_in_count / registered_count) * 100)
            if registered_count > 0 else 0
        )

        if checked_in_count == 0:
            session_status = "AWAITING ENTRY"

        elif checked_in_count >= registered_count:
            session_status = "COMPLETED"

        else:
            session_status = "IN PROGRESS"

        attendance_data.append({
            "session_id": session.id,
            "session_title": session.title,
            "registered": registered_count,
            "checked_in": checked_in_count,
            "pending": pending_count,
            "progress": progress,
            "capacity": session.capacity,
            "status": session_status
        })

        total_registered += registered_count
        total_checked_in += checked_in_count

    total_pending = max(
        total_registered - total_checked_in, 0
    )

    overall_progress = (
        round((total_checked_in / total_registered) * 100)
        if total_registered > 0 else 0
    )

    return jsonify({
        "total_registered": total_registered,
        "total_checked_in": total_checked_in,
        "total_pending": total_pending,
        "overall_progress": overall_progress,
        "sessions": attendance_data
    })


# ==========================================
# PARTICIPANT VERIFICATION API
# ==========================================

@bp.route("/verify", methods=["POST"])
@login_required
def verify_participant():

    if current_user.role not in ("organizer", "volunteer_checker"):
        abort(403)

    data = request.get_json(silent=True) or {}

    code = data.get("participant_code", "").strip()
    session_id = data.get("session_id")

    if not code or not session_id:
        return jsonify({
            "valid": False,
            "message": "Participant code and session are required."
        }), 400

    try:
        session_id = int(session_id)
    except (TypeError, ValueError):
        return jsonify({
            "valid": False,
            "message": "Invalid session selection."
        }), 400

    session = db.session.get(Session, session_id)

    if not session or not can_access_event(session.event):
        return jsonify({
            "valid": False,
            "message": "Invalid session selection."
        }), 403
    
    if not session.is_active:
        return jsonify({
            "valid": False,
            "message": "This session is inactive."
        }), 400

    participant = Participant.query.filter_by(
        participant_code=code
    ).first()

    if not participant:
        return jsonify({
            "valid": False,
            "message": "Invalid participant code."
        }), 404

    if participant.code_expires_at <= datetime.utcnow():
        return jsonify({
            "valid": False,
            "message": "Participant registration code has expired."
        }), 400

    if participant.event_id != session.event_id:
        return jsonify({
            "valid": False,
            "message": "Participant is not registered for this workshop."
        }), 400

    existing = Checkin.query.filter_by(
        participant_id=participant.id,
        session_id=session.id
    ).first()

    attendance_count = Checkin.query.filter_by(
        session_id=session.id
    ).count()

    if existing:
        attendance_status = "Already checked in"
        can_check_in = False

    elif attendance_count >= session.capacity:
        attendance_status = "Session capacity reached"
        can_check_in = False

    else:
        attendance_status = "Eligible for check-in"
        can_check_in = True

    return jsonify({
        "valid": True,
        "can_check_in": can_check_in,
        "attendance_status": attendance_status,
        "participant": {
            "name": participant.name,
            "email": participant.email
        },
        "workshop": {
            "title": session.event.title
        },
        "session": {
            "title": session.title,
            "capacity": session.capacity,
            "attendance_count": attendance_count
        },
        "message": attendance_status
    })


# ==========================================
# ORGANIZER CHECK-IN
# ==========================================

@bp.route("/", methods=["GET", "POST"])
@login_required
def index():

    if current_user.role not in ("organizer", "volunteer_checker"):
        abort(403)
    # --------------------------------------
    # HANDLE CHECK-IN FORM SUBMISSION
    # --------------------------------------

    if request.method == "POST":

        code = request.form.get(
            "participant_code", ""
        ).strip()

        participant = Participant.query.filter_by(
            participant_code=code
        ).first()

        if not participant:
            flash("Invalid participant code.", "danger")
            return redirect(url_for("checkin.index"))

        if participant.code_expires_at <= datetime.utcnow():
            flash("Participant code has expired.", "danger")
            return redirect(url_for("checkin.index"))

        session_id = request.form.get("session_id", type=int)

        if not session_id:
            flash("Please select a session.", "danger")
            return redirect(url_for("checkin.index"))

        session = db.session.get(Session, session_id)

        if not session or not session.is_active:
            flash("Invalid or inactive session.", "danger")
            return redirect(url_for("checkin.index"))

        # Verify organizer ownership.
        if not can_access_event(session.event):
            abort(403)

        # Verify participant workshop registration.
        if session.event_id != participant.event_id:
            flash(
                "Participant is not registered for this event.",
                "danger"
            )
            return redirect(url_for("checkin.index"))

        # Prevent duplicate attendance.
        existing = Checkin.query.filter_by(
            participant_id=participant.id,
            session_id=session.id
        ).first()

        if existing:
            flash("Participant has already checked in.", "warning")
            return redirect(url_for("checkin.index"))

        # Lock session while checking capacity.
        db.session.refresh(session, with_for_update=True)

        attendance_count = Checkin.query.filter_by(
            session_id=session.id
        ).count()

        if attendance_count >= session.capacity:
            flash("This session has reached its capacity.", "danger")
            return redirect(url_for("checkin.index"))

        checkin = Checkin(
            participant_id=participant.id,
            session_id=session.id,
            checked_in_by=current_user.id
        )

        audit = AuditEntry(
            user_id=current_user.id,
            action="PARTICIPANT_CHECKIN",
            details=(
                f"Participant {participant.id} checked into "
                f"session {session.id}"
            )
        )

        db.session.add(checkin)
        db.session.add(audit)

        try:
            db.session.commit()
            flash("Check-in successful!", "success")

        except Exception:
            db.session.rollback()
            flash(
                "Check-in could not be completed. Please try again.",
                "danger"
            )

        return redirect(url_for("checkin.index"))

    # --------------------------------------
    # 
    # --------------------------------------
    # GET ORGANIZER'S / CHECKER'S ACTIVE SESSIONS
    # --------------------------------------

    if current_user.role == "organizer":

        sessions_query = (
            Session.query
            .join(Event)
            .filter(
                Event.created_by == current_user.id,
                Session.is_active.is_(True)
            )
        )

    elif current_user.role == "volunteer_checker":

        assigned_event_ids = db.session.query(
            CheckerAssignment.event_id
        ).filter_by(
            checker_id=current_user.id
        )

        sessions_query = Session.query.filter(
            Session.event_id.in_(assigned_event_ids),
            Session.is_active.is_(True)
        )

    else:
        abort(403)

    sessions = sessions_query.order_by(
        Session.start_time.asc()
    ).all()

    # --------------------------------------
    # ATTENDANCE INTELLIGENCE
    # --------------------------------------

    attendance_data = []

    total_registered = 0
    total_checked_in = 0

    for session in sessions:

        registered_count = Participant.query.filter_by(
            event_id=session.event_id
        ).count()

        checked_in_count = Checkin.query.filter_by(
            session_id=session.id
        ).count()

        pending_count = max(
            registered_count - checked_in_count, 0
        )

        progress = (
            round((checked_in_count / registered_count) * 100)
            if registered_count > 0 else 0
        )

        # ----------------------------------
        # SMART ENTRY STATUS
        # ----------------------------------

        if checked_in_count == 0:
            session_status = "AWAITING ENTRY"

        elif checked_in_count >= registered_count:
            session_status = "COMPLETED"

        else:
            session_status = "IN PROGRESS"

        # ----------------------------------
        # SESSION ATTENDANCE DATA
        # ----------------------------------

        attendance_data.append({
            "session_title": session.title,
            "registered": registered_count,
            "checked_in": checked_in_count,
            "pending": pending_count,
            "progress": progress,
            "capacity": session.capacity,
            "status": session_status
        })

        total_registered += registered_count
        total_checked_in += checked_in_count

    # --------------------------------------
    # OVERALL ATTENDANCE
    # --------------------------------------

    total_pending = max(
        total_registered - total_checked_in, 0
    )

    overall_progress = (
        round((total_checked_in / total_registered) * 100)
        if total_registered > 0 else 0
    )

    # --------------------------------------
    # RENDER CHECK-IN PAGE
    # --------------------------------------

    return render_template(
        "checkin.html",
        sessions=sessions,
        attendance_data=attendance_data,
        total_registered=total_registered,
        total_checked_in=total_checked_in,
        total_pending=total_pending,
        overall_progress=overall_progress
    )
