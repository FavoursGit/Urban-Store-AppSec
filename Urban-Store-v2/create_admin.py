
from app import app
from models import db, User
from werkzeug.security import generate_password_hash
from getpass import getpass

with app.app_context():
    existing_admin = User.query.filter_by(
        email="admin@urbanstore.test"
    ).first()

    if existing_admin:
        print("Admin account already exists.")
    else:
        password = getpass("Enter admin password: ")

        if not 12 <= len(password) <= 128:
            raise SystemExit("Password must be 12–128 characters.")

        admin = User(
            username="admin",
            email="admin@urbanstore.test",
            password_hash=generate_password_hash(password),
            role="admin"
        )

        db.session.add(admin)
        db.session.commit()

        print("Admin account created successfully!")
