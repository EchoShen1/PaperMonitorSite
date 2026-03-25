from sqlalchemy import Column, Integer, String, Text, DateTime
from datetime import datetime
from config.database import Base


class Paper(Base):
    __tablename__ = "papers"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    url = Column(String, unique=True, nullable=False, index=True)
    source = Column(String, nullable=False)  # arxiv/scholar/rss/blog
    authors = Column(Text, nullable=True)
    abstract = Column(Text, nullable=True)
    published_date = Column(DateTime, nullable=True)
    discovered_at = Column(DateTime, default=datetime.utcnow)
