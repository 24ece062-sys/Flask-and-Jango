
from getpass import getpass
from werkzeug.security import generate_password_hash

from app import create_app, db
from app.models import User


app = create_app()

with app.app_context():

    print("\n===== EventSync Admin Account Creation =====\n")

    name = input("Enter Admin Name: ").strip()
    email = input("Enter Admin Email: ").strip().lower()

    if not name or not email:
        print("Name and email are required.")
        raise SystemExit

    existing_user = User.query.filter_by(email=email).first()

    if existing_user:
        print("This email already exists. Choose another email.")
        raise SystemExit

    password = getpass("Enter Admin Password: ")
    confirm_password = getpass("Confirm Admin Password: ")

    if len(password) < 8:
        print("Password must contain at least 8 characters.")
        raise SystemExit

    if password != confirm_password:
        print("Passwords do not match.")
        raise SystemExit

    admin = User(
        name=name,
        email=email,
        password_hash=generate_password_hash(password),
        role="admin",
        is_active=True
    )

    db.session.add(admin)
    db.session.commit()

    print("\nAdmin account created successfully!")
    print("You can now log in using the shared EventSync login page.")
