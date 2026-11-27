from argon2 import PasswordHasher
from sqlmodel import Session, select
from app.models.user import User
from app.schemas.user import UserCreate

password_hasher = PasswordHasher()

def create_user(session: Session, user_data: UserCreate) -> User:
    existing_email = session.exec(
        select(User).where(User.email == user_data.email)
    ).first()

    if existing_email:
        raise ValueError("Diese E-Mail-Adresse ist bereits registriert.")

    existing_username = session.exec(
        select(User).where(User.username == user_data.username)
    ).first()

    if existing_username:
        raise ValueError("Dieser Benutzername ist bereits vergeben.")

    user = User(
        username=user_data.username,
        email=user_data.email,
        password_hash=password_hasher.hash(user_data.password),
        role="user"
    )

    session.add(user)
    session.commit()
    session.refresh(user)

    return user

def get_user_by_email(session: Session, email: str) -> User | None:
    return session.exec(
        select(User).where(User.email == email)
    ).first()


def verify_password(plain_password: str, password_hash: str) -> bool:
    try:
        return password_hasher.verify(password_hash, plain_password)
    except Exception:
        return False