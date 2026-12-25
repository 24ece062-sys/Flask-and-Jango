
from getpass import getpass
from werkzeug.security import generate_password_hash

from app import create_app, db
from app.models import User

app = create_app()

with app.app_context():
    name = input("Enter organizer name: ").strip()
    email = input("Enter organizer email: ").strip().lower()
    password = getpass("Enter organizer password: ")

    if not name or not email or not password:
        print("All fields are required.")

    elif User.query.filter_by(email=email).first():
        print("An account with this email already exists.")

    else:
        organizer = User(
            name=name,
            email=email,
            password_hash=generate_password_hash(password),
            role="organizer"
        )

        db.session.add(organizer)
        db.session.commit()

        print("Organizer account created successfully!")
