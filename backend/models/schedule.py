from sqlalchemy import Column, Integer, String, ForeignKey, Boolean, DateTime, UniqueConstraint
from sqlalchemy.orm import relationship
from datetime import datetime
from config.database import Base


class Schedule(Base):
    __tablename__ = "schedules"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    time = Column(String, nullable=False)  # Format: "HH:MM"
    paper_limit = Column(Integer, default=5)
    timezone = Column(String, nullable=False)  # e.g., "America/New_York"
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    last_sent_at = Column(DateTime, nullable=True)

    # Relationships
    user = relationship("User", back_populates="schedule")
    notifications = relationship("Notification", back_populates="schedule")
