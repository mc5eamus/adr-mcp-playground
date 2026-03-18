from fastapi import APIRouter, Depends, HTTPException, status
from passlib.hash import pbkdf2_sha256
from sqlalchemy.orm import Session

from app.api.schemas.auth import (
    LoginRequest,
    RegisterRequest,
    TokenResponse,
    UserResponse,
)
from app.auth.dependencies import get_current_user, require_role
from app.auth.jwt_handler import create_access_token
from app.auth.models import UserModel
from app.database import get_db

router = APIRouter(prefix="/api/auth", tags=["Auth"])


@router.post("/login", response_model=TokenResponse)
def login(body: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(UserModel).filter_by(username=body.username).first()
    if not user or not pbkdf2_sha256.verify(body.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password",
        )
    token = create_access_token({"sub": user.username, "role": user.role})
    return TokenResponse(
        access_token=token, username=user.username, role=user.role
    )


@router.post("/register", response_model=UserResponse, status_code=201)
def register(
    body: RegisterRequest,
    db: Session = Depends(get_db),
    _admin: UserModel = Depends(require_role("admin")),
):
    """Register a new user. Admin-only."""
    existing = db.query(UserModel).filter_by(username=body.username).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Username already exists",
        )
    user = UserModel(
        username=body.username,
        hashed_password=pbkdf2_sha256.hash(body.password),
        role=body.role,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return UserResponse(id=user.id, username=user.username, role=user.role)


@router.get("/me", response_model=UserResponse)
def get_me(user: UserModel = Depends(get_current_user)):
    return UserResponse(id=user.id, username=user.username, role=user.role)


def seed_admin(db: Session) -> None:
    """Create a default admin if no users exist."""
    if db.query(UserModel).count() == 0:
        admin = UserModel(
            username="admin",
            hashed_password=pbkdf2_sha256.hash("admin"),
            role="admin",
        )
        db.add(admin)
        db.commit()
