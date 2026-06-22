from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlmodel import Session, select

from app.core.auth import create_access_token, hash_password, verify_password
from app.db import engine
from app.models import RoleEnum, User
from app.schemas import ProfessorCreate, StudentCreate, Token

router = APIRouter()


@router.post("/register/student", response_model=Token)
def register_student(user_in: StudentCreate) -> Token:
    with Session(engine) as session:
        statement = select(User).where(User.email == user_in.email)
        existing = session.exec(statement).first()
        if existing:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered")

        user = User(
            name=user_in.name,
            email=user_in.email,
            password_hash=hash_password(user_in.password),
            role=RoleEnum.STUDENT,
            status="ACTIVE",
            created_at=datetime.utcnow(),
        )
        session.add(user)
        session.commit()
        session.refresh(user)

        access_token = create_access_token(data={"sub": user.user_id, "role": user.role})
        return Token(access_token=access_token)


@router.post("/register/professor", response_model=Token)
def register_professor(user_in: ProfessorCreate) -> Token:
    with Session(engine) as session:
        statement = select(User).where(User.email == user_in.email)
        existing = session.exec(statement).first()
        if existing:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered")

        user = User(
            name=user_in.name,
            email=user_in.email,
            password_hash=hash_password(user_in.password),
            role=RoleEnum.PROFESSOR,
            status="PENDING_VERIFICATION",
            created_at=datetime.utcnow(),
        )
        session.add(user)
        session.commit()
        session.refresh(user)

        access_token = create_access_token(data={"sub": user.user_id, "role": user.role})
        return Token(access_token=access_token)


@router.post("/login", response_model=Token)
def login(form_data: OAuth2PasswordRequestForm = Depends()) -> Token:
    with Session(engine) as session:
        statement = select(User).where(User.email == form_data.username)
        user = session.exec(statement).first()
        if not user or not verify_password(form_data.password, user.password_hash):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
        if user.status != "ACTIVE":
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Account is not active")

        access_token = create_access_token(data={"sub": user.user_id, "role": user.role})
        return Token(access_token=access_token)
