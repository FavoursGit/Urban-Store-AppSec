from pathlib import Path
from shutil import copy2
from getpass import getpass

root = Path(__file__).resolve().parent
active = root / "instance" / "shop.db"
if active.exists():
    raise SystemExit("Existing database found. Stop Flask, back it up and move it before running setup. No data overwritten.")
passwords = {}
for name in ("customer_a", "customer_b", "admin"):
    password = getpass(f"Choose a local test password for {name}: ")
    if not 12 <= len(password) <= 128:
        raise SystemExit("Passwords must be 12–128 characters. No data copied.")
    passwords[name] = password
active.parent.mkdir(exist_ok=True)
copy2(root / "fixtures" / "shop-template.db", active)
from app import app
from models import db, User
from werkzeug.security import generate_password_hash
with app.app_context():
    for name in ("customer_a", "customer_b"):
        user = User.query.filter_by(username=name).one()
        user.password_hash = generate_password_hash(passwords[name])
    db.session.add(User(username="admin", email="admin@urbanstore.test", password_hash=generate_password_hash(passwords["admin"]), role="admin"))
    db.session.commit()
print("Ready: customer_a@urbanstore.test, customer_b@urbanstore.test, admin@urbanstore.test")
