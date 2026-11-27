from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlmodel import Session
from app.database.session import get_session
from app.schemas.user import UserCreate, UserRead, UserLogin, Token
from app.services.user_service import (
    create_user,
    get_user_by_email,
    verify_password
)
from app.core.security import create_access_token
from app.core.dependencies import get_current_user
from app.models.user import User
from app.core.rate_limiter import limiter

router = APIRouter()

@router.post(
    "/register",
    response_model=UserRead,
    status_code=status.HTTP_201_CREATED
)
def register(
    user_data: UserCreate,
    session: Session = Depends(get_session)
):
    try:
        return create_user(session, user_data)
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error)
        )

@router.post("/login", response_model=Token)
@limiter.limit("5/minute")
def login(
    request: Request,
    login_data: UserLogin,
    session: Session = Depends(get_session)
):
    user = get_user_by_email(session, login_data.email)

    if not user or not verify_password(
        login_data.password,
        user.password_hash
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="E-Mail-Adresse oder Passwort ist falsch."
        )

    access_token = create_access_token(user.id)
    return {
        "access_token": access_token,
        "token_type": "bearer"
    }

@router.get("/me", response_model=UserRead)
def get_me(
    current_user: User = Depends(get_current_user)
):
    return current_user