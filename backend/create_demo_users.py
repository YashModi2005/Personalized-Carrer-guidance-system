"""Creates one student and one admin login for trying the app, and prints them.

Run it again to get new passwords. No passwords are stored in the code.
"""
import secrets

import auth
import config
import database
import privacy

if config.PRODUCTION:
    raise SystemExit("Demo accounts are for development only. Create your admin account on the website.")

database.init_db()
print("\nDemo logins")
for username, role in (("demo_student", "student"), ("demo_admin", "counselor")):
    password = f"{secrets.token_hex(4)}-a1"
    hashed = auth.get_password_hash(password)
    if not database.create_user(username, hashed, role):
        database.set_password(username, hashed)
    if role == "student":
        database.accept_notice(database.get_user_by_username(username)["id"], privacy.NOTICE_VERSION, "adult")
    print(f"  {username}  password: {password}")
print(f"\nThe admin login also asks for the admin secret key: {config.ADMIN_SECRET_KEY}")
print("(It is stored in backend/.env as ADMIN_SECRET_KEY.)\n")
