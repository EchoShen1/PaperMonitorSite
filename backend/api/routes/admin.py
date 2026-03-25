"""
Admin Routes
Handles admin operations: user management and activity monitoring
"""

import logging
import json
from typing import List, Optional
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status, Query
from pydantic import BaseModel
from sqlalchemy.orm import Session
from sqlalchemy import desc, func

from config.database import get_db
from models import User, ActivityLog, Keyword, Schedule
from api.routes.auth import get_current_admin_user

logger = logging.getLogger(__name__)

router = APIRouter()


# Pydantic models
class UserListResponse(BaseModel):
    id: int
    telegram_chat_id: int
    username: Optional[str]
    first_name: Optional[str]
    last_name: Optional[str]
    is_admin: bool
    created_at: datetime
    last_login: Optional[datetime]
    keyword_count: int
    has_schedule: bool

    class Config:
        from_attributes = True


class ActivityLogResponse(BaseModel):
    id: int
    user_id: int
    username: Optional[str]
    action: str
    details: Optional[str]
    timestamp: datetime

    class Config:
        from_attributes = True


class UserStatsResponse(BaseModel):
    total_users: int
    active_users_today: int
    users_with_schedules: int
    total_keywords: int


@router.get("/users", response_model=List[UserListResponse])
async def get_users(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    current_admin: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """
    Get all users (admin only)

    Args:
        skip: Number of users to skip
        limit: Maximum number of users to return
        current_admin: Current admin user
        db: Database session

    Returns:
        List of users
    """
    users = db.query(User).order_by(desc(User.created_at)).offset(skip).limit(limit).all()

    result = []
    for user in users:
        keyword_count = db.query(Keyword).filter(Keyword.user_id == user.id).count()
        has_schedule = db.query(Schedule).filter(Schedule.user_id == user.id).first() is not None

        result.append({
            "id": user.id,
            "telegram_chat_id": user.telegram_chat_id,
            "username": user.username,
            "first_name": user.first_name,
            "last_name": user.last_name,
            "is_admin": user.is_admin,
            "created_at": user.created_at,
            "last_login": user.last_login,
            "keyword_count": keyword_count,
            "has_schedule": has_schedule
        })

    return result


@router.get("/users/{user_id}")
async def get_user_details(
    user_id: int,
    current_admin: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """
    Get detailed user information (admin only)

    Args:
        user_id: User ID
        current_admin: Current admin user
        db: Database session

    Returns:
        User details
    """
    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    # Get keywords
    keywords = db.query(Keyword).filter(Keyword.user_id == user_id).all()

    # Get schedule
    schedule = db.query(Schedule).filter(Schedule.user_id == user_id).first()

    # Get recent activity
    activities = db.query(ActivityLog).filter(
        ActivityLog.user_id == user_id
    ).order_by(desc(ActivityLog.timestamp)).limit(20).all()

    return {
        "user": {
            "id": user.id,
            "telegram_chat_id": user.telegram_chat_id,
            "username": user.username,
            "first_name": user.first_name,
            "last_name": user.last_name,
            "is_admin": user.is_admin,
            "created_at": user.created_at,
            "last_login": user.last_login
        },
        "keywords": [{"id": kw.id, "keyword": kw.keyword, "created_at": kw.created_at} for kw in keywords],
        "schedule": {
            "time": schedule.time,
            "paper_limit": schedule.paper_limit,
            "timezone": schedule.timezone,
            "is_active": schedule.is_active,
            "last_sent_at": schedule.last_sent_at
        } if schedule else None,
        "recent_activities": [
            {
                "action": act.action,
                "details": act.details,
                "timestamp": act.timestamp
            } for act in activities
        ]
    }


@router.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(
    user_id: int,
    current_admin: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """
    Delete a user (admin only)

    Args:
        user_id: User ID
        current_admin: Current admin user
        db: Database session

    Returns:
        No content
    """
    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    # Prevent deleting yourself
    if user.id == current_admin.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete yourself"
        )

    db.delete(user)
    db.commit()

    return None


@router.patch("/users/{user_id}/admin")
async def toggle_admin_status(
    user_id: int,
    is_admin: bool,
    current_admin: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """
    Toggle user admin status (admin only)

    Args:
        user_id: User ID
        is_admin: New admin status
        current_admin: Current admin user
        db: Database session

    Returns:
        Updated user
    """
    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    # Prevent removing your own admin status
    if user.id == current_admin.id and not is_admin:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot remove your own admin status"
        )

    user.is_admin = is_admin
    db.commit()

    return {
        "id": user.id,
        "username": user.username,
        "is_admin": user.is_admin
    }


@router.get("/activity", response_model=List[ActivityLogResponse])
async def get_activity_logs(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    action: Optional[str] = Query(None),
    current_admin: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """
    Get activity logs (admin only)

    Args:
        skip: Number of logs to skip
        limit: Maximum number of logs to return
        action: Filter by action type
        current_admin: Current admin user
        db: Database session

    Returns:
        List of activity logs
    """
    query = db.query(ActivityLog, User).join(User)

    if action:
        query = query.filter(ActivityLog.action == action)

    query = query.order_by(desc(ActivityLog.timestamp))

    results = query.offset(skip).limit(limit).all()

    logs = []
    for activity, user in results:
        logs.append({
            "id": activity.id,
            "user_id": activity.user_id,
            "username": user.username or f"{user.first_name} {user.last_name}",
            "action": activity.action,
            "details": activity.details,
            "timestamp": activity.timestamp
        })

    return logs


@router.get("/stats", response_model=UserStatsResponse)
async def get_stats(
    current_admin: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """
    Get system statistics (admin only)

    Args:
        current_admin: Current admin user
        db: Database session

    Returns:
        System statistics
    """
    total_users = db.query(User).count()

    # Active users today (logged in today)
    today = datetime.utcnow().date()
    active_users_today = db.query(User).filter(
        func.date(User.last_login) == today
    ).count()

    users_with_schedules = db.query(Schedule).filter(
        Schedule.is_active == True
    ).count()

    total_keywords = db.query(Keyword).count()

    return {
        "total_users": total_users,
        "active_users_today": active_users_today,
        "users_with_schedules": users_with_schedules,
        "total_keywords": total_keywords
    }
