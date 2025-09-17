import os
from getpass import getpass
from werkzeug.security import generate_password_hash
from .models import AdminCred
from . import db

def ensure_admin_credentials(app):
    with app.app_context():
        if AdminCred.query.first():
            return
        env_user = os.getenv('ADMIN_USERNAME')
        env_pass = os.getenv('ADMIN_PASSWORD')
        if env_user and env_pass:
            username, password = env_user, env_pass
        else:
            print("=== Admin setup ===")
            username = input("Create admin username: ").strip()
            password = getpass("Create admin password: ").strip()
        cred = AdminCred(username=username, password_hash=generate_password_hash(password))
        db.session.add(cred)
        db.session.commit()
        print("Admin credentials saved.")
