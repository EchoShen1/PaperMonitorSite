"""
Database initialization script
Creates all tables and optionally seeds with test data
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from config.database import Base, engine, init_db
from models import User, Keyword, Paper, UserPaper, Schedule, Notification, ActivityLog
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def create_tables():
    """Create all database tables"""
    logger.info("Creating database tables...")

    try:
        # Create all tables
        Base.metadata.create_all(bind=engine)
        logger.info("✅ Database tables created successfully!")

        # List created tables
        logger.info("\nCreated tables:")
        for table in Base.metadata.sorted_tables:
            logger.info(f"  - {table.name}")

    except Exception as e:
        logger.error(f"❌ Error creating tables: {e}")
        raise


def seed_test_data():
    """Seed database with test data (optional)"""
    from datetime import datetime
    from config.database import SessionLocal

    logger.info("\nSeeding test data...")
    db = SessionLocal()

    try:
        # Check if data already exists
        existing_users = db.query(User).count()
        if existing_users > 0:
            logger.info("Database already has data. Skipping seed.")
            return

        # Create test admin user
        admin_user = User(
            telegram_chat_id=111111111,
            username="admin",
            first_name="Admin",
            last_name="User",
            is_admin=True,
            created_at=datetime.utcnow()
        )
        db.add(admin_user)

        # Create test regular user
        test_user = User(
            telegram_chat_id=222222222,
            username="testuser",
            first_name="Test",
            last_name="User",
            is_admin=False,
            created_at=datetime.utcnow()
        )
        db.add(test_user)

        db.commit()
        db.refresh(admin_user)
        db.refresh(test_user)

        # Add test keywords for test user
        keywords = [
            Keyword(user_id=test_user.id, keyword="machine learning", created_at=datetime.utcnow()),
            Keyword(user_id=test_user.id, keyword="deep learning", created_at=datetime.utcnow()),
            Keyword(user_id=test_user.id, keyword="neural networks", created_at=datetime.utcnow()),
        ]

        for kw in keywords:
            db.add(kw)

        # Add test schedule for test user
        schedule = Schedule(
            user_id=test_user.id,
            time="09:00",
            paper_limit=5,
            timezone="UTC",
            is_active=True,
            created_at=datetime.utcnow()
        )
        db.add(schedule)

        # Add test paper
        paper = Paper(
            title="Attention Is All You Need",
            url="https://arxiv.org/abs/1706.03762",
            source="arxiv",
            authors="Vaswani et al.",
            abstract="The dominant sequence transduction models are based on complex recurrent or convolutional neural networks...",
            published_date=datetime(2017, 6, 12),
            discovered_at=datetime.utcnow()
        )
        db.add(paper)

        db.commit()

        logger.info("✅ Test data seeded successfully!")
        logger.info(f"\nTest accounts created:")
        logger.info(f"  Admin: telegram_chat_id={admin_user.telegram_chat_id}")
        logger.info(f"  User: telegram_chat_id={test_user.telegram_chat_id}")

    except Exception as e:
        logger.error(f"❌ Error seeding data: {e}")
        db.rollback()
        raise
    finally:
        db.close()


def main():
    """Main initialization function"""
    logger.info("=" * 60)
    logger.info("PaperMonitorSite Database Initialization")
    logger.info("=" * 60)

    # Create tables
    create_tables()

    # Ask if user wants to seed test data
    response = input("\nSeed database with test data? [y/N]: ")
    if response.lower() == 'y':
        seed_test_data()
    else:
        logger.info("Skipping test data seed.")

    logger.info("\n" + "=" * 60)
    logger.info("✅ Database initialization complete!")
    logger.info("=" * 60)
    logger.info("\nDatabase location: ./database/papers.db")
    logger.info("\nYou can now run:")
    logger.info("  - python run_bot.py (start bot + scheduler)")
    logger.info("  - python main.py (start API server)")


if __name__ == "__main__":
    main()
