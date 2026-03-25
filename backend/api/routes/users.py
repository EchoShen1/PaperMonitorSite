"""
Users Routes
Handles user profile and schedule management
"""

import logging
from typing import Optional
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from config.database import get_db
from models import Schedule, ActivityLog
from api.routes.auth import get_current_user, User

logger = logging.getLogger(__name__)

router = APIRouter()


# Pydantic models
class ScheduleResponse(BaseModel):
    id: int
    time: str
    paper_limit: int
    timezone: str
    is_active: bool
    created_at: datetime
    last_sent_at: Optional[datetime]

    class Config:
        from_attributes = True


class ScheduleUpdate(BaseModel):
    time: str
    paper_limit: int = 5
    timezone: str = "UTC"


@router.get("/schedule", response_model=Optional[ScheduleResponse])
async def get_schedule(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get user's notification schedule

    Args:
        current_user: Current authenticated user
        db: Database session

    Returns:
        Schedule or None
    """
    schedule = db.query(Schedule).filter(
        Schedule.user_id == current_user.id
    ).first()

    return schedule


@router.post("/schedule", response_model=ScheduleResponse, status_code=status.HTTP_201_CREATED)
async def create_or_update_schedule(
    schedule_data: ScheduleUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Create or update notification schedule

    Args:
        schedule_data: Schedule data
        current_user: Current authenticated user
        db: Database session

    Returns:
        Created/updated schedule
    """
    # Validate time format
    try:
        hour, minute = schedule_data.time.split(':')
        hour = int(hour)
        minute = int(minute)
        if not (0 <= hour <= 23 and 0 <= minute <= 59):
            raise ValueError
    except:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid time format. Use HH:MM (e.g., 09:00)"
        )

    # Validate paper limit
    if schedule_data.paper_limit < 1 or schedule_data.paper_limit > 20:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Paper limit must be between 1 and 20"
        )

    # Check if schedule exists
    schedule = db.query(Schedule).filter(
        Schedule.user_id == current_user.id
    ).first()

    if schedule:
        # Update existing schedule
        schedule.time = schedule_data.time
        schedule.paper_limit = schedule_data.paper_limit
        schedule.timezone = schedule_data.timezone
        schedule.is_active = True
        action = "updated"
    else:
        # Create new schedule
        schedule = Schedule(
            user_id=current_user.id,
            time=schedule_data.time,
            paper_limit=schedule_data.paper_limit,
            timezone=schedule_data.timezone,
            is_active=True,
            created_at=datetime.utcnow()
        )
        db.add(schedule)
        action = "created"

    # Log activity
    activity = ActivityLog(
        user_id=current_user.id,
        action='schedule_update',
        details=f'{{"time": "{schedule_data.time}", "paper_limit": {schedule_data.paper_limit}, "action": "{action}"}}',
        timestamp=datetime.utcnow()
    )
    db.add(activity)

    db.commit()
    db.refresh(schedule)

    return schedule


@router.delete("/schedule", status_code=status.HTTP_204_NO_CONTENT)
async def delete_schedule(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Delete notification schedule

    Args:
        current_user: Current authenticated user
        db: Database session

    Returns:
        No content
    """
    schedule = db.query(Schedule).filter(
        Schedule.user_id == current_user.id
    ).first()

    if not schedule:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Schedule not found"
        )

    db.delete(schedule)

    # Log activity
    activity = ActivityLog(
        user_id=current_user.id,
        action='schedule_remove',
        details='{}',
        timestamp=datetime.utcnow()
    )
    db.add(activity)

    db.commit()

    return None
