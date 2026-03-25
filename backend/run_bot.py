"""
Bot Runner
Runs both Telegram bot and scheduler service together
"""

import logging
import asyncio
from config.database import init_db
from services.telegram_bot import start_bot
from services.scheduler_service import start_scheduler

# Configure logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)


def main():
    """Main entry point for bot and scheduler"""
    logger.info("=" * 60)
    logger.info("Starting PaperMonitorSite Bot Service")
    logger.info("=" * 60)

    # Initialize database
    logger.info("Initializing database...")
    init_db()
    logger.info("Database initialized")

    # Start scheduler
    logger.info("Starting scheduler service...")
    start_scheduler()
    logger.info("Scheduler started")

    # Start Telegram bot (blocking)
    logger.info("Starting Telegram bot...")
    start_bot()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        logger.info("\nShutting down gracefully...")
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        raise
