from sqlalchemy import Column, Integer, ForeignKey, Text, Boolean, DateTime
from datetime import datetime
from config.database import Base


class UserPaper(Base):
    """Many-to-many relationship between users and papers"""
    __tablename__ = "user_papers"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    paper_id = Column(Integer, ForeignKey("papers.id"), nullable=False)
    matched_keywords = Column(Text, nullable=False)  # JSON array of matched keywords
    notified = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
