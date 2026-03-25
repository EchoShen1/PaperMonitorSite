"""
Papers Routes
Handles paper retrieval and browsing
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
from models import Paper, UserPaper
from api.routes.auth import get_current_user, User

logger = logging.getLogger(__name__)

router = APIRouter()


# Pydantic models
class PaperResponse(BaseModel):
    id: int
    title: str
    url: str
    source: str
    authors: Optional[str]
    abstract: Optional[str]
    published_date: Optional[datetime]
    discovered_at: datetime
    matched_keywords: Optional[List[str]] = None
    notified: Optional[bool] = None

    class Config:
        from_attributes = True


@router.get("", response_model=List[PaperResponse])
@router.get("/", response_model=List[PaperResponse])
async def get_papers(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    only_unnotified: bool = Query(False),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get papers for current user

    Args:
        skip: Number of papers to skip
        limit: Maximum number of papers to return
        only_unnotified: Only return unnotified papers
        current_user: Current authenticated user
        db: Database session

    Returns:
        List of papers
    """
    query = db.query(Paper, UserPaper).join(UserPaper).filter(
        UserPaper.user_id == current_user.id
    )

    if only_unnotified:
        query = query.filter(UserPaper.notified == False)

    query = query.order_by(desc(Paper.discovered_at))

    results = query.offset(skip).limit(limit).all()

    papers = []
    for paper, user_paper in results:
        paper_dict = {
            "id": paper.id,
            "title": paper.title,
            "url": paper.url,
            "source": paper.source,
            "authors": paper.authors,
            "abstract": paper.abstract,
            "published_date": paper.published_date,
            "discovered_at": paper.discovered_at,
            "matched_keywords": json.loads(user_paper.matched_keywords) if user_paper.matched_keywords else [],
            "notified": user_paper.notified
        }
        papers.append(paper_dict)

    return papers


@router.get("/{paper_id}", response_model=PaperResponse)
async def get_paper(
    paper_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get a specific paper

    Args:
        paper_id: Paper ID
        current_user: Current authenticated user
        db: Database session

    Returns:
        Paper details
    """
    result = db.query(Paper, UserPaper).join(UserPaper).filter(
        Paper.id == paper_id,
        UserPaper.user_id == current_user.id
    ).first()

    if not result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Paper not found"
        )

    paper, user_paper = result

    return {
        "id": paper.id,
        "title": paper.title,
        "url": paper.url,
        "source": paper.source,
        "authors": paper.authors,
        "abstract": paper.abstract,
        "published_date": paper.published_date,
        "discovered_at": paper.discovered_at,
        "matched_keywords": json.loads(user_paper.matched_keywords) if user_paper.matched_keywords else [],
        "notified": user_paper.notified
    }


@router.get("/stats/summary")
async def get_paper_stats(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get paper statistics for current user

    Args:
        current_user: Current authenticated user
        db: Database session

    Returns:
        Paper statistics
    """
    total_papers = db.query(UserPaper).filter(
        UserPaper.user_id == current_user.id
    ).count()

    unnotified_papers = db.query(UserPaper).filter(
        UserPaper.user_id == current_user.id,
        UserPaper.notified == False
    ).count()

    # Get papers by source
    papers_by_source = db.query(
        Paper.source,
        func.count(Paper.id)
    ).join(UserPaper).filter(
        UserPaper.user_id == current_user.id
    ).group_by(Paper.source).all()

    source_stats = {source: count for source, count in papers_by_source}

    return {
        "total_papers": total_papers,
        "unnotified_papers": unnotified_papers,
        "papers_by_source": source_stats
    }
