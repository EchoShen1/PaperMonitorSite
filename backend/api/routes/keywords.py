"""
Keywords Routes
Handles keyword management for users
"""

import logging
from typing import List
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from config.database import get_db
from models import Keyword, ActivityLog
from api.routes.auth import get_current_user, User

logger = logging.getLogger(__name__)

router = APIRouter()


# Pydantic models
class KeywordCreate(BaseModel):
    keyword: str


class KeywordResponse(BaseModel):
    id: int
    keyword: str
    created_at: datetime

    class Config:
        from_attributes = True


@router.get("", response_model=List[KeywordResponse])
@router.get("/", response_model=List[KeywordResponse])
async def get_keywords(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get all keywords for current user

    Args:
        current_user: Current authenticated user
        db: Database session

    Returns:
        List of keywords
    """
    keywords = db.query(Keyword).filter(
        Keyword.user_id == current_user.id
    ).order_by(Keyword.created_at.desc()).all()

    return keywords


@router.post("", response_model=KeywordResponse, status_code=status.HTTP_201_CREATED)
@router.post("/", response_model=KeywordResponse, status_code=status.HTTP_201_CREATED)
async def create_keyword(
    keyword_data: KeywordCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Create a new keyword

    Args:
        keyword_data: Keyword data
        current_user: Current authenticated user
        db: Database session

    Returns:
        Created keyword
    """
    keyword_text = keyword_data.keyword.lower().strip()

    if not keyword_text:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Keyword cannot be empty"
        )

    # Check if keyword already exists
    existing = db.query(Keyword).filter(
        Keyword.user_id == current_user.id,
        Keyword.keyword == keyword_text
    ).first()

    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Keyword already exists"
        )

    # Create keyword
    keyword = Keyword(
        user_id=current_user.id,
        keyword=keyword_text,
        created_at=datetime.utcnow()
    )

    db.add(keyword)

    # Log activity
    activity = ActivityLog(
        user_id=current_user.id,
        action='keyword_add',
        details=f'{{"keyword": "{keyword_text}"}}',
        timestamp=datetime.utcnow()
    )
    db.add(activity)

    db.commit()
    db.refresh(keyword)

    return keyword


@router.delete("/{keyword_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_keyword(
    keyword_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Delete a keyword

    Args:
        keyword_id: Keyword ID
        current_user: Current authenticated user
        db: Database session

    Returns:
        No content
    """
    keyword = db.query(Keyword).filter(
        Keyword.id == keyword_id,
        Keyword.user_id == current_user.id
    ).first()

    if not keyword:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Keyword not found"
        )

    keyword_text = keyword.keyword

    # Delete keyword
    db.delete(keyword)

    # Log activity
    activity = ActivityLog(
        user_id=current_user.id,
        action='keyword_delete',
        details=f'{{"keyword": "{keyword_text}"}}',
        timestamp=datetime.utcnow()
    )
    db.add(activity)

    db.commit()

    return None
