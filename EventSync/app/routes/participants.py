
import secrets
import io
from datetime import datetime, timedelta

import qrcode

from flask import (
    Blueprint, render_template, request,
    redirect, url_for, flash, abort, send_file
)
from flask_login import login_required, current_user

from app import db
from app.models import Event, Participant


bp = Blueprint("participants", __name__, url_prefix="/participants")


# Participant Registration
@bp.route("/register/<int:event_id>", methods=["GET", "POST"])
def register(event_id):

    event = db.get_or_404(Event, event_id)

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()

        if not name or not email:
            flash("Name and email are required.", "danger")
            return render_template("register.html", event=event)

        existing_registration = Participant.query.filter_by(
            event_id=event.id,
            email=email
        ).first()

        if existing_registration:
            flash(
                "You have already registered for this workshop.",
                "warning"
            )
            return redirect(url_for("events.index"))

        participant_code = secrets.token_urlsafe(12)

        participant = Participant(
            event_id=event.id,
            name=name,
            email=email,
            participant_code=participant_code,
            code_expires_at=event.end_date + timedelta(hours=24)
        )

        db.session.add(participant)
        db.session.commit()

        flash(
            f"Registration successful! Your participant code is: {participant_code}",
            "success"
        )

        return redirect(url_for("events.index"))

    return render_template("register.html", event=event)


# Participant Dashboard
@bp.route("/dashboard")
@login_required
def dashboard():

    # Only participants can access this dashboard.
    if current_user.role != "participant":
        abort(403)

    registrations = (
        Participant.query
        .filter_by(email=current_user.email)
        .order_by(Participant.registered_at.desc())
        .all()
    )

    total_registrations = len(registrations)

    total_checkins = sum(
        len(participant.checkins)
        for participant in registrations
    )

    return render_template(
        "participant_dashboard.html",
        registrations=registrations,
        total_registrations=total_registrations,
        total_checkins=total_checkins
    )


# Generate Participant QR Code
@bp.route("/qr/<int:participant_id>")
@login_required
def participant_qr(participant_id):

    # Only participants can access QR codes.
    if current_user.role != "participant":
        abort(403)

    # Participants can only access their own QR code.
    participant = Participant.query.filter_by(
        id=participant_id,
        email=current_user.email
    ).first_or_404()

    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=10,
        border=4
    )

    # QR contains the unique participant registration code.
    qr.add_data(participant.participant_code)
    qr.make(fit=True)

    qr_image = qr.make_image(
        fill_color="#243653",
        back_color="white"
    )

    image_buffer = io.BytesIO()
    qr_image.save(image_buffer, format="PNG")
    image_buffer.seek(0)

    return send_file(
        image_buffer,
        mimetype="image/png",
        download_name=f"EventSync_QR_{participant.id}.png"
    )
