"""Transforms already registered User into Admin-user

In backend Folder (call): python -m app.database.create_admin admin@schule.de
"""
import sys
from sqlmodel import Session, select
from app.database.connection import engine
from app.models import User

def make_admin(email: str) -> None:
    with Session(engine) as session:
        user = session.exec(select(User).where(User.email == email)).first()
        if user is None:
            sys.exit(f"Kein Benutzer mit der E-Mail {email} gefunden.")
        user.role = "admin"
        session.add(user)
        session.commit()
        print(f"{email} ist jetzt Admin.")

if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Aufruf: python -m app.database.create_admin <email>")
    make_admin(sys.argv[1])
