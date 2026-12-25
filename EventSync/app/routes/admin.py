from flask import (
    Blueprint, render_template, request,
    redirect, url_for, flash
)
from flask_login import login_required, current_user
from werkzeug.security import generate_password_hash
from werkzeug.security import check_password_hash

from app.models import User, Event, Participant
from app import db


bp = Blueprint("admin", __name__, url_prefix="/admin")


@bp.route("/dashboard")
@login_required
def dashboard():

    if current_user.role != "admin":
        return "Access Denied", 403

    total_organizers = User.query.filter_by(
        role="organizer"
    ).count()

    active_organizers = User.query.filter_by(
        role="organizer",
        is_active=True
    ).count()

    total_workshops = Event.query.count()

    return render_template(
        "admin/dashboard.html",
        total_organizers=total_organizers,
        active_organizers=active_organizers,
        total_workshops=total_workshops
    )


@bp.route("/organizers")
@login_required
def manage_organizers():

    if current_user.role != "admin":
        return "Access Denied", 403

    organizers = User.query.filter_by(
        role="organizer"
    ).order_by(User.created_at.desc()).all()

    return render_template(
        "admin/organizers.html",
        organizers=organizers
    )

@bp.route("/organizers/create", methods=["GET", "POST"])
@login_required
def create_organizer():

    if current_user.role != "admin":
        return "Access Denied", 403

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if not name or not email or not password:
            flash("All fields are required.", "warning")
            return redirect(url_for("admin.create_organizer"))

        if User.query.filter_by(email=email).first():
            flash("This email address is already registered.", "warning")
            return redirect(url_for("admin.create_organizer"))

        if len(password) < 8:
            flash("Password must contain at least 8 characters.", "warning")
            return redirect(url_for("admin.create_organizer"))

        if password != confirm_password:
            flash("Passwords do not match.", "warning")
            return redirect(url_for("admin.create_organizer"))

        organizer = User(
            name=name,
            email=email,
            password_hash=generate_password_hash(password),
            role="organizer",
            is_active=True
        )

        db.session.add(organizer)
        db.session.commit()

        flash("Organizer account created successfully!", "success")
        return redirect(url_for("admin.manage_organizers"))

    return render_template("admin/organizer_form.html")


@bp.route("/organizers/edit/<int:user_id>", methods=["GET", "POST"])
@login_required
def edit_organizer(user_id):

    if current_user.role != "admin":
        return "Access Denied", 403

    organizer = User.query.filter_by(
        id=user_id,
        role="organizer"
    ).first_or_404()

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()

        if not name or not email:
            flash("Name and email are required.", "warning")
            return redirect(url_for("admin.edit_organizer", user_id=user_id))

        existing_user = User.query.filter(
            User.email == email,
            User.id != user_id
        ).first()

        if existing_user:
            flash("This email address is already registered.", "warning")
            return redirect(url_for("admin.edit_organizer", user_id=user_id))

        organizer.name = name
        organizer.email = email

        db.session.commit()

        flash("Organizer details updated successfully!", "success")
        return redirect(url_for("admin.manage_organizers"))

    return render_template(
        "admin/edit_organizer.html",
        organizer=organizer
    )


@bp.route("/organizers/toggle/<int:user_id>", methods=["POST"])
@login_required
def toggle_organizer(user_id):

    if current_user.role != "admin":
        return "Access Denied", 403

    organizer = User.query.filter_by(
        id=user_id,
        role="organizer"
    ).first_or_404()

    organizer.is_active = not organizer.is_active

    db.session.commit()

    if organizer.is_active:
        flash("Organizer account activated successfully!", "success")
    else:
        flash("Organizer account deactivated successfully!", "warning")

    return redirect(url_for("admin.manage_organizers"))

@bp.route("/organizers/<int:user_id>/workshops")
@login_required
def organizer_workshops(user_id):

    if current_user.role != "admin":
        return "Access Denied", 403

    organizer = User.query.filter_by(
        id=user_id,
        role="organizer"
    ).first_or_404()

    workshops = Event.query.filter_by(
        created_by=organizer.id
    ).order_by(Event.created_at.desc()).all()

    return render_template(
        "admin/organizer_workshops.html",
        organizer=organizer,
        workshops=workshops
    )

@bp.route("/workshops")
@login_required
def all_workshops():

    if current_user.role != "admin":
        return "Access Denied", 403

    workshops = Event.query.order_by(
        Event.created_at.desc()
    ).all()

    return render_template(
        "admin/all_workshops.html",
        workshops=workshops
    )

@bp.route("/organizers/reset-password/<int:user_id>", methods=["GET", "POST"])
@login_required
def reset_organizer_password(user_id):

    if current_user.role != "admin":
        return "Access Denied", 403

    organizer = User.query.filter_by(
        id=user_id,
        role="organizer"
    ).first_or_404()

    if request.method == "POST":

        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if len(password) < 8:
            flash("Password must contain at least 8 characters.", "warning")
            return redirect(
                url_for("admin.reset_organizer_password", user_id=user_id)
            )

        if password != confirm_password:
            flash("Passwords do not match.", "warning")
            return redirect(
                url_for("admin.reset_organizer_password", user_id=user_id)
            )

        organizer.password_hash = generate_password_hash(password)

        db.session.commit()

        flash("Organizer password reset successfully!", "success")
        return redirect(url_for("admin.manage_organizers"))

    return render_template(
        "admin/reset_organizer_password.html",
        organizer=organizer
    )

@bp.route("/participants")
@login_required
def manage_participants():

    if current_user.role != "admin":
        return "Access Denied", 403

    participants = Participant.query.order_by(
        Participant.registered_at.desc()
    ).all()

    return render_template(
        "admin/participants.html",
        participants=participants
    )