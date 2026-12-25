
from datetime import datetime

from flask_login import UserMixin
from sqlalchemy import UniqueConstraint, Index

from app import db, login_manager


class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=True)
    google_id = db.Column(db.String(255), unique=True, nullable=True)

    role = db.Column(
        db.String(20),
        nullable=False,
        default="participant"
    )

    is_active = db.Column(
        db.Boolean,
        nullable=False,
        default=True
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


class Event(db.Model):
    __tablename__ = "events"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text)
    location = db.Column(db.String(200))
    start_date = db.Column(db.DateTime, nullable=False)
    end_date = db.Column(db.DateTime, nullable=False)
    created_by = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    organizer = db.relationship(
    "User",
    foreign_keys=[created_by],
    backref="created_events"
    )
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    sessions = db.relationship(
        "Session",
        backref="event",
        cascade="all, delete-orphan"
    )

    participants = db.relationship(
        "Participant",
        backref="event",
        cascade="all, delete-orphan"
    )


class Session(db.Model):
    __tablename__ = "sessions"

    id = db.Column(db.Integer, primary_key=True)
    event_id = db.Column(db.Integer, db.ForeignKey("events.id"), nullable=False)
    title = db.Column(db.String(150), nullable=False)
    start_time = db.Column(db.DateTime, nullable=False)
    end_time = db.Column(db.DateTime, nullable=False)
    capacity = db.Column(db.Integer, nullable=False)
    is_active = db.Column(db.Boolean, default=True)

    checkins = db.relationship(
        "Checkin",
        backref="session",
        cascade="all, delete-orphan"
    )


class Participant(db.Model):
    __tablename__ = "participants"

    id = db.Column(db.Integer, primary_key=True)
    event_id = db.Column(db.Integer, db.ForeignKey("events.id"), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    participant_code = db.Column(db.String(50), unique=True, nullable=False)
    code_expires_at = db.Column(db.DateTime, nullable=False)
    registered_at = db.Column(db.DateTime, default=datetime.utcnow)

    checkins = db.relationship(
        "Checkin",
        backref="participant",
        cascade="all, delete-orphan"
    )


class Checkin(db.Model):
    __tablename__ = "checkins"

    id = db.Column(db.Integer, primary_key=True)
    participant_id = db.Column(
        db.Integer,
        db.ForeignKey("participants.id"),
        nullable=False
    )
    session_id = db.Column(
        db.Integer,
        db.ForeignKey("sessions.id"),
        nullable=False
    )
    checked_in_at = db.Column(db.DateTime, default=datetime.utcnow)
    checked_in_by = db.Column(db.Integer, db.ForeignKey("users.id"))

    __table_args__ = (
        UniqueConstraint(
            "participant_id",
            "session_id",
            name="unique_participant_session_checkin"
        ),
    )


class AuditEntry(db.Model):
    __tablename__ = "audit_entries"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"))
    action = db.Column(db.String(100), nullable=False)
    details = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    __table_args__ = (
        Index("idx_audit_created_at", "created_at"),
    )


class CheckerAssignment(db.Model):
    __tablename__ = "checker_assignments"

    id = db.Column(db.Integer, primary_key=True)

    checker_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    event_id = db.Column(
        db.Integer,
        db.ForeignKey("events.id"),
        nullable=False
    )

    assigned_by = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    assigned_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    checker = db.relationship(
        "User",
        foreign_keys=[checker_id]
    )

    event = db.relationship(
        "Event",
        backref="checker_assignments"
    )

    organizer = db.relationship(
        "User",
        foreign_keys=[assigned_by]
    )

    __table_args__ = (
        UniqueConstraint(
            "checker_id",
            "event_id",
            name="unique_checker_event_assignment"
        ),
    )
