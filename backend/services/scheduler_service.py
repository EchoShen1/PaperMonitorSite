"""
Scheduler Service
Runs periodic tasks: paper fetching/matching and scheduled notifications
"""

import logging
import asyncio
from datetime import datetime
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.triggers.interval import IntervalTrigger
from config.settings import settings
from config.database import SessionLocal
from services.paper_matcher import fetch_and_match_papers
from services.notification_service import process_schedules

logger = logging.getLogger(__name__)


class SchedulerService:
    """Service for running scheduled tasks"""

    def __init__(self):
        self.scheduler = AsyncIOScheduler()
        logger.info("SchedulerService initialized")

    def start(self):
        """Start the scheduler"""
        logger.info("Starting scheduler...")

        # Schedule paper fetching/matching (every N hours)
        self.scheduler.add_job(
            self.run_paper_matching,
            trigger=IntervalTrigger(hours=settings.scraper_interval_hours),
            id='paper_matching',
            name='Fetch and match papers',
            replace_existing=True
        )

        # Schedule notification checking (every minute)
        self.scheduler.add_job(
            self.check_scheduled_notifications,
            trigger=CronTrigger(minute='*'),  # Every minute
            id='notification_check',
            name='Check scheduled notifications',
            replace_existing=True
        )

        self.scheduler.start()
        logger.info("Scheduler started successfully")

    def stop(self):
        """Stop the scheduler"""
        logger.info("Stopping scheduler...")
        self.scheduler.shutdown()
        logger.info("Scheduler stopped")

    async def run_paper_matching(self):
        """Run paper fetching and matching cycle"""
        logger.info("Running paper matching cycle...")
        db = SessionLocal()

        try:
            # Fetch papers from last 24 hours, limit to 20 papers
            fetch_and_match_papers(db, days_back=1, use_scholar=False, max_papers=20)
            logger.info("Paper matching cycle completed")

        except Exception as e:
            logger.error(f"Error in paper matching cycle: {e}")
        finally:
            db.close()

    async def check_scheduled_notifications(self):
        """Check and process scheduled notifications"""
        current_time = datetime.utcnow().strftime("%H:%M")
        logger.info(f"Checking scheduled notifications for {current_time}")

        db = SessionLocal()

        try:
            await process_schedules(db, current_time)

        except Exception as e:
            logger.error(f"Error processing scheduled notifications: {e}")
        finally:
            db.close()


# Global instance
scheduler_service = SchedulerService()


def start_scheduler():
    """Start the scheduler service"""
    scheduler_service.start()


def stop_scheduler():
    """Stop the scheduler service"""
    scheduler_service.stop()
