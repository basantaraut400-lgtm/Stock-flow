
import secrets
import string

from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.api.routes.deps import get_db, get_current_session, get_current_user
from app.models.shop import Shop
from app.models.user import User
from app.schemas.auth import (
    ShopRegistrationRequest,
    ShopRegistrationResponse,
    LoginRequest,
    LoginResponse,
)
from app.core.security import (
    hash_password,
    verify_password,
    generate_session_token,
    hash_token,
)

from app.models import AuthSession





router = APIRouter(prefix="/api/auth", tags=["Authentication"])


def generate_shop_code(db: Session) -> str:
    """Generate a unique StockFlow shop code."""
    characters = string.ascii_uppercase + string.digits

    for _ in range(10):
        code = "SF" + "".join(
            secrets.choice(characters) for _ in range(8)
        )

        existing = db.scalar(
            select(Shop.id).where(Shop.shop_code == code)
        )

        if existing is None:
            return code

    raise HTTPException(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        detail="Could not generate a shop code. Please try again.",
    )


@router.post(
    "/register",
    response_model=ShopRegistrationResponse,
    status_code=status.HTTP_201_CREATED,
)
def register_shop(
    payload: ShopRegistrationRequest,
    db: Session = Depends(get_db),
):
    """Register a new shop and its owner account."""

    shop = Shop(
        shop_code=generate_shop_code(db),
        name=payload.shop_name,
    )

    try:
        db.add(shop)
        db.flush()

        owner = User(
            shop_id=shop.id,
            full_name=payload.owner_name,
            email=str(payload.email).lower(),
            password_hash=hash_password(payload.password),
            role="owner",
            is_active=True,
        )

        db.add(owner)
        db.commit()
        db.refresh(shop)
        db.refresh(owner)

        return ShopRegistrationResponse(
            shop_id=str(shop.id),
            shop_code=shop.shop_code,
            shop_name=shop.name,
            owner_id=str(owner.id),
            owner_name=owner.full_name,
            email=owner.email,
            message="Shop registered successfully.",
        )

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Registration could not be completed because of a database conflict.",
        )

    except Exception:
        db.rollback()
        raise


@router.post(
    "/login",
    response_model=LoginResponse,
)
def login(
    payload: LoginRequest,
    db: Session = Depends(get_db),
):
    """Authenticate a shop user and create a database session."""

    shop = db.scalar(
        select(Shop).where(
            Shop.shop_code == payload.shop_code
        )
    )

    if shop is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid shop code, email, or password.",
        )

    user = db.scalar(
        select(User).where(
            User.shop_id == shop.id,
            User.email == str(payload.email).lower(),
        )
    )

    if (
        user is None
        or not user.is_active
        or not verify_password(payload.password, user.password_hash)
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid shop code, email, or password.",
        )

    access_token = generate_session_token()
    expires_at = datetime.now(timezone.utc) + timedelta(hours=12)

    auth_session = AuthSession(
        user_id=user.id,
        shop_id=shop.id,
        token_hash=hash_token(access_token),
        expires_at=expires_at,
    )

    try:
        db.add(auth_session)
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Could not create a login session. Please try again.",
        )

    return LoginResponse(
        access_token=access_token,
        token_type="bearer",
        expires_at=expires_at,
    )

@router.post("/logout")
def logout(
    current_session: AuthSession = Depends(get_current_session),
    db: Session = Depends(get_db),
):
    """Revoke the current login session."""

    current_session.revoked_at = datetime.now(timezone.utc)
    db.commit()

    return {"message": "Logged out successfully."}

@router.get("/me")
def get_me(
    current_user: User = Depends(get_current_user),
):
    """Return the currently authenticated user's details."""

    return {
        "user_id": str(current_user.id),
        "shop_id": str(current_user.shop_id),
        "full_name": current_user.full_name,
        "email": current_user.email,
        "role": current_user.role,
    }