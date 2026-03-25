"""
Authentication Routes
Handles Telegram OAuth login and JWT token generation
"""

import logging
import hashlib
import hmac
from datetime import datetime, timedelta
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from sqlalchemy.orm import Session
import jwt

from config.settings import settings
from config.database import get_db
from models import User, ActivityLog

logger = logging.getLogger(__name__)

router = APIRouter()
security = HTTPBearer()


# Pydantic models
class TelegramAuthData(BaseModel):
    id: int
    first_name: str
    last_name: Optional[str] = None
    username: Optional[str] = None
    photo_url: Optional[str] = None
    auth_date: int
    hash: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str
    user: dict


class UserResponse(BaseModel):
    id: int
    telegram_chat_id: int
    username: Optional[str]
    first_name: Optional[str]
    last_name: Optional[str]
    photo_url: Optional[str]
    is_admin: bool


def verify_telegram_auth(auth_data: TelegramAuthData) -> bool:
    """
    Verify Telegram authentication data

    Args:
        auth_data: Telegram auth data from widget

    Returns:
        True if valid, False otherwise
    """
    # Create data check string
    check_hash = auth_data.hash
    data_check_arr = []

    for key, value in auth_data.dict(exclude={'hash'}).items():
        if value is not None:
            data_check_arr.append(f"{key}={value}")

    data_check_arr.sort()
    data_check_string = '\n'.join(data_check_arr)

    # Create secret key
    secret_key = hashlib.sha256(settings.telegram_bot_token.encode()).digest()

    # Calculate hash
    calculated_hash = hmac.new(
        secret_key,
        data_check_string.encode(),
        hashlib.sha256
    ).hexdigest()

    # Verify hash
    if calculated_hash != check_hash:
        return False

    # Check auth date (should be within 24 hours)
    current_timestamp = int(datetime.utcnow().timestamp())
    if current_timestamp - auth_data.auth_date > 86400:  # 24 hours
        return False

    return True


def create_access_token(user_id: int) -> str:
    """
    Create JWT access token

    Args:
        user_id: User ID

    Returns:
        JWT token string
    """
    expire = datetime.utcnow() + timedelta(minutes=settings.jwt_expire_minutes)

    payload = {
        "user_id": user_id,
        "exp": expire
    }

    token = jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)
    return token


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> User:
    """
    Get current user from JWT token

    Args:
        credentials: HTTP authorization credentials
        db: Database session

    Returns:
        User object

    Raises:
        HTTPException: If token is invalid or user not found
    """
    try:
        token = credentials.credentials
        payload = jwt.decode(token, settings.jwt_secret_key, algorithms=[settings.jwt_algorithm])
        user_id = payload.get("user_id")

        if user_id is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authentication credentials"
            )

        user = db.query(User).filter(User.id == user_id).first()

        if user is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found"
            )

        return user

    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has expired"
        )
    except jwt.JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token"
        )


def get_current_admin_user(current_user: User = Depends(get_current_user)) -> User:
    """
    Get current admin user

    Args:
        current_user: Current user from token

    Returns:
        User object if admin

    Raises:
        HTTPException: If user is not admin
    """
    if not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )

    return current_user


@router.post("/telegram-login", response_model=TokenResponse)
async def telegram_login(auth_data: TelegramAuthData, db: Session = Depends(get_db)):
    """
    Login with Telegram OAuth

    Args:
        auth_data: Telegram authentication data
        db: Database session

    Returns:
        Access token and user data
    """
    # Verify Telegram auth
    if not verify_telegram_auth(auth_data):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid Telegram authentication"
        )

    # Get or create user
    user = db.query(User).filter(User.telegram_chat_id == auth_data.id).first()

    if not user:
        # Create new user
        user = User(
            telegram_chat_id=auth_data.id,
            username=auth_data.username,
            first_name=auth_data.first_name,
            last_name=auth_data.last_name,
            photo_url=auth_data.photo_url,
            created_at=datetime.utcnow()
        )
        db.add(user)
        db.commit()
        db.refresh(user)

        # Log registration
        activity = ActivityLog(
            user_id=user.id,
            action='register',
            details='{"source": "web"}',
            timestamp=datetime.utcnow()
        )
        db.add(activity)

    # Update last login
    user.last_login = datetime.utcnow()

    # Log login
    activity = ActivityLog(
        user_id=user.id,
        action='login',
        details='{"source": "web"}',
        timestamp=datetime.utcnow()
    )
    db.add(activity)
    db.commit()

    # Create access token
    access_token = create_access_token(user.id)

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "telegram_chat_id": user.telegram_chat_id,
            "username": user.username,
            "first_name": user.first_name,
            "last_name": user.last_name,
            "photo_url": user.photo_url,
            "is_admin": user.is_admin
        }
    }


@router.get("/me", response_model=UserResponse)
async def get_me(current_user: User = Depends(get_current_user)):
    """
    Get current user info

    Args:
        current_user: Current authenticated user

    Returns:
        User data
    """
    return {
        "id": current_user.id,
        "telegram_chat_id": current_user.telegram_chat_id,
        "username": current_user.username,
        "first_name": current_user.first_name,
        "last_name": current_user.last_name,
        "photo_url": current_user.photo_url,
        "is_admin": current_user.is_admin
    }


@router.post("/logout")
async def logout(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Logout user (log activity)

    Args:
        current_user: Current authenticated user
        db: Database session

    Returns:
        Success message
    """
    # Log logout
    activity = ActivityLog(
        user_id=current_user.id,
        action='logout',
        details='{"source": "web"}',
        timestamp=datetime.utcnow()
    )
    db.add(activity)
    db.commit()

    return {"message": "Logged out successfully"}
