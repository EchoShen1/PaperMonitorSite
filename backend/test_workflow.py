"""
Test complete paper matching and notification workflow
"""

import asyncio
import logging
from config.database import SessionLocal, init_db
from models import User, Keyword
from services.paper_matcher import fetch_and_match_papers, get_user_papers
from services.notification_service import send_latest_papers

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def setup_test_user(db):
    """Create a test user with keywords"""
    logger.info("Setting up test user...")

    # Check if test user exists
    test_user = db.query(User).filter(User.telegram_chat_id == 999999999).first()

    if not test_user:
        test_user = User(
            telegram_chat_id=999999999,
            username="test_user",
            first_name="Test",
            last_name="User",
            is_admin=False
        )
        db.add(test_user)
        db.commit()
        db.refresh(test_user)
        logger.info(f"Created test user with ID: {test_user.id}")
    else:
        logger.info(f"Test user already exists with ID: {test_user.id}")

    # Add test keywords
    test_keywords = ["transformer", "attention mechanism", "neural networks"]

    for kw_text in test_keywords:
        existing = db.query(Keyword).filter(
            Keyword.user_id == test_user.id,
            Keyword.keyword == kw_text
        ).first()

        if not existing:
            keyword = Keyword(user_id=test_user.id, keyword=kw_text)
            db.add(keyword)
            logger.info(f"Added keyword: {kw_text}")

    db.commit()
    return test_user


def test_paper_matching():
    """Test paper fetching and matching"""
    logger.info("\n" + "=" * 60)
    logger.info("Testing Paper Matching")
    logger.info("=" * 60)

    db = SessionLocal()

    try:
        # Setup test user
        test_user = setup_test_user(db)

        # Run matching cycle
        logger.info("\nFetching and matching papers...")
        fetch_and_match_papers(db, days_back=7, use_scholar=False)

        # Get matched papers
        papers = get_user_papers(db, test_user.id, limit=5, only_unnotified=True)

        logger.info(f"\nFound {len(papers)} papers for test user:")
        for i, paper in enumerate(papers, 1):
            logger.info(f"\n{i}. {paper.title}")
            logger.info(f"   Source: {paper.source}")
            logger.info(f"   URL: {paper.url}")

        return test_user.id, len(papers) > 0

    finally:
        db.close()


async def test_notification(user_id: int):
    """Test sending notification"""
    logger.info("\n" + "=" * 60)
    logger.info("Testing Notification Service")
    logger.info("=" * 60)

    db = SessionLocal()

    try:
        logger.info("\nNote: This will attempt to send a Telegram message")
        logger.info("Make sure TELEGRAM_BOT_TOKEN is configured in .env")

        response = input("\nProceed with sending test notification? [y/N]: ")

        if response.lower() == 'y':
            success = await send_latest_papers(db, user_id, limit=3)

            if success:
                logger.info("✅ Notification sent successfully!")
            else:
                logger.info("❌ Failed to send notification")
        else:
            logger.info("Skipped notification test")

    finally:
        db.close()


def main():
    """Run all tests"""
    logger.info("\n🧪 Paper Matching & Notification Test Suite\n")

    # Initialize database
    init_db()

    try:
        # Test paper matching
        user_id, has_papers = test_paper_matching()

        if has_papers:
            # Test notification
            asyncio.run(test_notification(user_id))
        else:
            logger.info("\n⚠️  No papers found. Skipping notification test.")
            logger.info("Try running the test again or adjusting keywords.")

        logger.info("\n" + "=" * 60)
        logger.info("✅ Tests completed!")
        logger.info("=" * 60)

    except KeyboardInterrupt:
        logger.info("\n\nTests interrupted by user")
    except Exception as e:
        logger.error(f"\n❌ Error: {e}", exc_info=True)


if __name__ == "__main__":
    main()
