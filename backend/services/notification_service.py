"""
Notification Service
Handles sending paper recommendations to users via Telegram
"""

import logging
import json
from typing import List, Optional
from datetime import datetime
from sqlalchemy.orm import Session
from telegram import Bot
from telegram.error import TelegramError
from config.settings import settings
from models import User, Paper, UserPaper, Notification, Schedule
from services.paper_matcher import get_user_papers, mark_as_notified

logger = logging.getLogger(__name__)


class NotificationService:
    """Service for sending notifications to users"""

    def __init__(self):
        self.bot = Bot(token=settings.telegram_bot_token)
        logger.info("NotificationService initialized")

    async def send_papers_to_user(
        self,
        db: Session,
        user: User,
        papers: List[Paper],
        schedule_id: Optional[int] = None
    ) -> bool:
        """
        Send papers to a user via Telegram

        Args:
            db: Database session
            user: User object
            papers: List of Paper objects to send
            schedule_id: Optional schedule ID (None for manual /latest)

        Returns:
            True if successful, False otherwise
        """
        if not papers:
            logger.info(f"No papers to send to user {user.id}")
            return True  # Not an error, just no papers available

        try:
            # Telegram message limit is 4096 characters
            # Split papers into batches if needed
            MAX_MESSAGE_LENGTH = 4000  # Leave some buffer

            batches = []
            current_batch = []

            for paper in papers:
                # Try adding this paper to current batch
                test_batch = current_batch + [paper]
                test_message = self._format_papers_message(test_batch)

                if len(test_message) > MAX_MESSAGE_LENGTH and current_batch:
                    # Current batch is full, start a new one
                    batches.append(current_batch)
                    current_batch = [paper]
                else:
                    current_batch.append(paper)

            # Add the last batch
            if current_batch:
                batches.append(current_batch)

            logger.info(f"Sending {len(papers)} papers in {len(batches)} batch(es) to user {user.id}")

            # Send each batch
            for batch_num, batch in enumerate(batches, 1):
                message = self._format_papers_message(batch)

                # Add batch info if multiple batches
                if len(batches) > 1:
                    header = f"📦 Batch {batch_num}/{len(batches)}\n\n"
                    message = header + message

                await self.bot.send_message(
                    chat_id=user.telegram_chat_id,
                    text=message,
                    parse_mode='HTML',
                    disable_web_page_preview=True
                )

            # Log notification
            paper_ids = [paper.id for paper in papers]
            notification = Notification(
                user_id=user.id,
                schedule_id=schedule_id,
                papers_sent=json.dumps(paper_ids),
                sent_at=datetime.utcnow()
            )
            db.add(notification)

            # Mark papers as notified
            mark_as_notified(db, user.id, paper_ids)

            # Update schedule last_sent_at if this is a scheduled notification
            if schedule_id:
                schedule = db.query(Schedule).filter(Schedule.id == schedule_id).first()
                if schedule:
                    schedule.last_sent_at = datetime.utcnow()

            db.commit()

            logger.info(f"Sent {len(papers)} papers to user {user.id}")
            return True

        except TelegramError as e:
            logger.error(f"Telegram error sending to user {user.id}: {e}")
            db.rollback()
            return False
        except Exception as e:
            logger.error(f"Error sending papers to user {user.id}: {e}")
            db.rollback()
            return False

    def _escape_html(self, text: str) -> str:
        """
        Escape special characters for HTML

        Args:
            text: Text to escape

        Returns:
            Escaped text
        """
        if not text:
            return ""
        text = text.replace('&', '&amp;')
        text = text.replace('<', '&lt;')
        text = text.replace('>', '&gt;')
        return text

    def _format_papers_message(self, papers: List[Paper]) -> str:
        """
        Format papers into a Telegram message using HTML

        Args:
            papers: List of Paper objects

        Returns:
            Formatted message string
        """
        message = f"📚 <b>Paper Recommendations</b> ({len(papers)} papers)\n\n"

        for i, paper in enumerate(papers, 1):
            # Truncate title if too long
            title = paper.title
            if len(title) > 100:
                title = title[:97] + "..."
            title = self._escape_html(title)

            message += f"<b>{i}. {title}</b>\n"

            # Add authors if available
            if paper.authors:
                authors = paper.authors
                if len(authors) > 100:
                    authors = authors[:97] + "..."
                authors = self._escape_html(authors)
                message += f"👥 {authors}\n"

            # Add source
            source = self._escape_html(paper.source)
            message += f"📍 Source: {source}\n"

            # Add abstract preview if available
            if paper.abstract:
                abstract = paper.abstract
                if len(abstract) > 200:
                    abstract = abstract[:197] + "..."
                abstract = self._escape_html(abstract)
                message += f"📝 {abstract}\n"

            # Add URL
            message += f"🔗 <a href=\"{paper.url}\">Read paper</a>\n"

            # Add discuss command
            message += f"💬 Discuss: /discuss {paper.id}\n"

            message += "\n"

        message += "---\n"
        message += "💡 Use /latest to get more papers anytime\n"
        message += "⚙️ Manage keywords: /keyword_list"

        return message

    async def send_latest_to_user(self, db: Session, user_id: int, limit: int = 5) -> bool:
        """
        Send latest papers to a user (for /latest command)

        Args:
            db: Database session
            user_id: User ID
            limit: Number of papers to send

        Returns:
            True if successful, False otherwise
        """
        try:
            user = db.query(User).filter(User.id == user_id).first()
            if not user:
                logger.error(f"User {user_id} not found")
                return False

            logger.info(f"Sending latest papers to user {user_id} (chat_id: {user.telegram_chat_id})")

            # Get latest unnotified papers
            papers = get_user_papers(db, user_id, limit, only_unnotified=True)
            logger.info(f"Found {len(papers)} unnotified papers for user {user_id}")

            if not papers:
                # Try to get any recent papers (even if already notified)
                papers = get_user_papers(db, user_id, limit, only_unnotified=False)
                logger.info(f"Found {len(papers)} total papers (including notified) for user {user_id}")

                if not papers:
                    try:
                        await self.bot.send_message(
                            chat_id=user.telegram_chat_id,
                            text="📭 No new papers found matching your keywords.\n\n"
                                 "Try adding more keywords with /keyword_add or check back later!"
                        )
                        return True
                    except Exception as e:
                        logger.error(f"Error sending no-papers message to user {user_id}: {e}")
                        return False

            result = await self.send_papers_to_user(db, user, papers, schedule_id=None)
            logger.info(f"send_papers_to_user returned {result} for user {user_id}")
            return result
        except Exception as e:
            logger.error(f"Unexpected error in send_latest_to_user for user {user_id}: {e}")
            import traceback
            traceback.print_exc()
            return False

    async def process_scheduled_notifications(self, db: Session, current_time: str):
        """
        Process scheduled notifications for users

        Args:
            db: Database session
            current_time: Current time in HH:MM format
        """
        logger.info(f"Processing scheduled notifications for time: {current_time}")

        # Get all active schedules for this time
        schedules = db.query(Schedule).filter(
            Schedule.is_active == True,
            Schedule.time == current_time
        ).all()

        logger.info(f"Found {len(schedules)} schedules for time {current_time}")

        for schedule in schedules:
            try:
                user = schedule.user

                # Check how many unnotified papers are available for this user
                from services.paper_matcher import get_user_papers, fetch_papers_for_user

                available_papers = get_user_papers(
                    db,
                    user.id,
                    limit=100,
                    only_unnotified=True
                )
                available_count = len(available_papers)

                logger.info(f"User {user.id} has {available_count} unnotified papers, needs {schedule.paper_limit}")

                # If less than 20 papers available for this user, fetch more
                if available_count < 20:
                    logger.info(f"Fetching more papers for user {user.id} (only {available_count} available)")
                    try:
                        fetch_papers_for_user(db, user.id, days_back=7, max_papers=20)
                        logger.info(f"Fetched new papers for user {user.id}")
                    except Exception as e:
                        logger.error(f"Error fetching papers for user {user.id}: {e}")

                # Get papers for user
                papers = get_user_papers(
                    db,
                    user.id,
                    limit=schedule.paper_limit,
                    only_unnotified=True
                )

                if papers:
                    await self.send_papers_to_user(db, user, papers, schedule_id=schedule.id)
                else:
                    logger.info(f"No new papers for user {user.id}, skipping notification")

            except Exception as e:
                logger.error(f"Error processing schedule {schedule.id}: {e}")
                continue

        logger.info("Scheduled notifications processing complete")


# Global instance
notification_service = NotificationService()


async def send_latest_papers(db: Session, user_id: int, limit: int = 5) -> bool:
    """Send latest papers to a user"""
    return await notification_service.send_latest_to_user(db, user_id, limit)


async def process_schedules(db: Session, current_time: str):
    """Process scheduled notifications"""
    await notification_service.process_scheduled_notifications(db, current_time)
