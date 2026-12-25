
from flask import (
    Blueprint,
    render_template,
    redirect,
    url_for,
    flash,
    request,
    current_app,
    session
)

from flask_login import (
    login_user,
    logout_user,
    login_required,
    current_user
)

from werkzeug.security import check_password_hash
from authlib.integrations.base_client.errors import OAuthError
from urllib.parse import urlparse, urljoin

from app.models import User
from app import db, oauth


bp = Blueprint("auth", __name__)


def is_safe_url(target):
    if not target:
        return False

    ref_url = urlparse(request.host_url)
    test_url = urlparse(urljoin(request.host_url, target))

    return (
        test_url.scheme in ("http", "https")
        and ref_url.netloc == test_url.netloc
    )


def get_dashboard_url(user):
    if user.role == "admin":
        return url_for("admin.dashboard")
    elif user.role == "organizer":
        return url_for("dashboard.index")
    elif user.role == "volunteer_checker":
        return url_for("checkin.index")
    elif user.role == "participant":
        return url_for("participants.dashboard")

    return None

@bp.route("/login", methods=["GET", "POST"])
def login():

    if current_user.is_authenticated:
        destination = get_dashboard_url(current_user._get_current_object())

        if destination:
            return redirect(destination)

        logout_user()
        flash("Your account role is not authorized.", "danger")

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        user = User.query.filter_by(email=email).first()

        if user and user.password_hash and check_password_hash(
            user.password_hash, password
        ):

            destination = get_dashboard_url(user)

            if not destination:
                flash("Your account role is not authorized.", "danger")
                return redirect(url_for("auth.login"))

            login_user(user)
            flash("Login successful!", "success")

            next_page = request.args.get("next")

            if next_page and is_safe_url(next_page):
                return redirect(next_page)

            return redirect(destination)

        flash("Invalid email or password.", "danger")

    return render_template("login.html")


@bp.route("/google")
def google_login():

    if current_user.is_authenticated:

        destination = get_dashboard_url(
            current_user._get_current_object()
        )

        if destination:
            return redirect(destination)

        logout_user()

    session["login_portal"] = "participant"

    redirect_uri = url_for(
        "auth.google_callback",
        _external=True
    )

    return oauth.google.authorize_redirect(redirect_uri)


@bp.route("/google/callback")
def google_callback():

    if current_user.is_authenticated:

        destination = get_dashboard_url(
            current_user._get_current_object()
        )

        if destination:
            return redirect(destination)

        logout_user()

    try:

        token = oauth.google.authorize_access_token()

        user_info = token.get("userinfo")

        if not user_info:
            user_info_response = oauth.google.get("userinfo")
            user_info = user_info_response.json()

        if not user_info:
            flash(
                "Unable to retrieve your Google account information.",
                "danger"
            )
            return redirect(url_for("auth.login"))

        if not user_info.get("email_verified"):
            flash(
                "Please use a Google account with a verified email.",
                "danger"
            )
            return redirect(url_for("auth.login"))

        google_id = user_info.get("sub")
        email = user_info.get("email", "").strip().lower()
        name = user_info.get("name") or email.split("@")[0]

        if not google_id or not email:
            flash(
                "Google account information is incomplete.",
                "danger"
            )
            return redirect(url_for("auth.login"))

        user = User.query.filter_by(
            google_id=google_id
        ).first()

        if not user:

            existing_user = User.query.filter_by(
                email=email
            ).first()

            if existing_user:

                if existing_user.google_id:
                    flash(
                        "This email is linked to another Google account.",
                        "danger"
                    )
                    return redirect(url_for("auth.login"))

                existing_user.google_id = google_id
                user = existing_user

            else:

                user = User(
                    name=name,
                    email=email,
                    google_id=google_id,
                    role="participant"
                )

                db.session.add(user)

        if user.role != "participant":
            db.session.rollback()
            flash(
                "Google login is available only for participant accounts.",
                "danger"
            )
            return redirect(url_for("auth.login"))

        db.session.commit()

        login_user(user)
        flash("Login successful!", "success")

        next_page = request.args.get("next")

        if next_page and is_safe_url(next_page):
            return redirect(next_page)

        return redirect(
            url_for("participants.dashboard")
        )

    except OAuthError:

        db.session.rollback()

        current_app.logger.exception(
            "Google OAuth callback error"
        )

        flash(
            "Google sign-in failed. Please try again.",
            "danger"
        )

        return redirect(url_for("auth.login"))


@bp.route("/logout")
@login_required
def logout():

    logout_user()

    flash(
        "You have been logged out.",
        "info"
    )

    return redirect(url_for("auth.login"))
