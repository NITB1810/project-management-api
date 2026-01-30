from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from db import get_session
from models.user import User
from schema.user import UserCreate, UserRead
from schema.auth import TokenResponse
from utils.security import hash_password, verify_password
from utils.jwt import create_access_token
from utils.activity_logger import log_activity

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=UserRead)
def register(
    user: UserCreate, 
    session: Session = Depends(get_session)
):
    if session.query(User).filter(User.email == user.email).first():
        raise HTTPException(400, "Email already registered")

    db_user = User(
        email=user.email,
        hashed_password=hash_password(user.password),
        role=user.role,
        is_active=True,
    )
    session.add(db_user)
    session.commit()
    session.refresh(db_user)

    log_activity(
        session=session,
        action="user registered",
        actor_id=db_user.id,
        entity_type="user",
        entity_id=db_user.id,
    )

    return db_user

@router.post("/login", response_model=TokenResponse)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    session: Session = Depends(get_session),
):
    user = session.query(User).filter(User.email == form_data.username).first()

    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token = create_access_token(
        data={"user_id": user.id, "role": user.role}
    )

    log_activity(
        session= session,
        action="user logged in",
        actor_id=user.id,
        entity_type="user",
        entity_id=user.id,
    )

    return {"access_token": token, "token_type": "bearer"}
