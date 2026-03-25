"""
Telegram Bot Service
Handles all bot commands and user interactions
"""

import logging
import json
from datetime import datetime
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)
from sqlalchemy.orm import Session
from config.settings import settings
from config.database import SessionLocal
from models import User, Keyword, Schedule, ActivityLog, Paper, Discussion
from services.llm_service import discuss_paper as llm_discuss_paper
from services.notification_service import send_latest_papers

# Configure logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)


def get_db():
    """Get database session"""
    db = SessionLocal()
    try:
        return db
    finally:
        pass


def log_activity(db: Session, user_id: int, action: str, details: dict = None):
    """Log user activity"""
    activity = ActivityLog(
        user_id=user_id,
        action=action,
        details=json.dumps(details) if details else None,
        timestamp=datetime.utcnow()
    )
    db.add(activity)
    db.commit()


def get_or_create_user(db: Session, telegram_user) -> User:
    """Get existing user or create new one"""
    user = db.query(User).filter(User.telegram_chat_id == telegram_user.id).first()

    if not user:
        # Create new user
        user = User(
            telegram_chat_id=telegram_user.id,
            username=telegram_user.username,
            first_name=telegram_user.first_name,
            last_name=telegram_user.last_name,
            created_at=datetime.utcnow()
        )
        db.add(user)
        db.commit()
        db.refresh(user)

        # Log registration
        log_activity(db, user.id, 'register', {
            'username': telegram_user.username,
            'first_name': telegram_user.first_name
        })
        logger.info(f"New user registered: {telegram_user.id}")

    return user


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /start command"""
    db = get_db()
    try:
        user = get_or_create_user(db, update.effective_user)

        welcome_message = f"""
👋 Welcome to TrenderLinkBot, {user.first_name}!

I help you stay updated with the latest research papers based on your interests.

🔍 **How it works:**
1. Add keywords you're interested in
2. Set a daily notification schedule
3. Receive curated paper recommendations

📝 **Available Commands:**
/help - Show all commands
/keyword_add <keyword> - Add a keyword
/keyword_list - View your keywords
/schedule <time> [num] - Set notification schedule
/latest - Get latest papers now

Let's get started! Try adding your first keyword with:
/keyword_add machine learning
"""
        await update.message.reply_text(welcome_message)

    finally:
        db.close()


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /help command"""
    help_text = """
📚 **TrenderLinkBot Commands**

**Keyword Management:**
/keyword_add <keyword> - Add a new keyword
/keyword_delete <keyword> - Remove a keyword
/keyword_list - Show all your keywords

**Notifications:**
/schedule <time> [num] - Set daily notification
  Example: /schedule 9:00 5
  (Sends 5 papers daily at 9:00 AM)
/remove_schedule - Remove your schedule

**Papers:**
/latest - Get latest papers immediately
/discuss <paper_id> - Start discussing a paper with AI
/end_discuss - Stop current discussion

**Help:**
/help - Show this message
/start - Welcome message

💡 **Tips:**
- Keywords are case-insensitive
- Default notification: 5 papers
- Time uses your Telegram timezone
- In discussion mode, just send messages to continue chatting about the paper
"""
    await update.message.reply_text(help_text)


async def keyword_add_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /keywordAdd command"""
    db = get_db()
    try:
        user = get_or_create_user(db, update.effective_user)

        # Check if keyword provided
        if not context.args:
            await update.message.reply_text(
                "❌ Please provide a keyword.\n\nUsage: /keyword_add <keyword>\nExample: /keyword_add deep learning"
            )
            return

        # Get keyword (join all args in case of multi-word keyword)
        keyword_text = " ".join(context.args).lower().strip()

        # Check if keyword already exists
        existing = db.query(Keyword).filter(
            Keyword.user_id == user.id,
            Keyword.keyword == keyword_text
        ).first()

        if existing:
            await update.message.reply_text(f"ℹ️ You already have the keyword: '{keyword_text}'")
            return

        # Add keyword
        keyword = Keyword(
            user_id=user.id,
            keyword=keyword_text,
            created_at=datetime.utcnow()
        )
        db.add(keyword)
        db.commit()

        # Log activity
        log_activity(db, user.id, 'keyword_add', {'keyword': keyword_text})

        # Get total keyword count
        total_keywords = db.query(Keyword).filter(Keyword.user_id == user.id).count()

        await update.message.reply_text(
            f"✅ Keyword added: '{keyword_text}'\n\n"
            f"You now have {total_keywords} keyword(s).\n"
            f"Use /keyword_list to see all your keywords."
        )

    finally:
        db.close()


async def keyword_delete_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /keywordDelete command"""
    db = get_db()
    try:
        user = get_or_create_user(db, update.effective_user)

        if not context.args:
            await update.message.reply_text(
                "❌ Please provide a keyword to delete.\n\nUsage: /keyword_delete <keyword>"
            )
            return

        keyword_text = " ".join(context.args).lower().strip()

        # Find and delete keyword
        keyword = db.query(Keyword).filter(
            Keyword.user_id == user.id,
            Keyword.keyword == keyword_text
        ).first()

        if not keyword:
            await update.message.reply_text(f"❌ Keyword not found: '{keyword_text}'")
            return

        db.delete(keyword)
        db.commit()

        # Log activity
        log_activity(db, user.id, 'keyword_delete', {'keyword': keyword_text})

        total_keywords = db.query(Keyword).filter(Keyword.user_id == user.id).count()

        await update.message.reply_text(
            f"✅ Keyword deleted: '{keyword_text}'\n\n"
            f"You now have {total_keywords} keyword(s)."
        )

    finally:
        db.close()


async def keyword_list_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /keywordList command"""
    db = get_db()
    try:
        user = get_or_create_user(db, update.effective_user)

        keywords = db.query(Keyword).filter(Keyword.user_id == user.id).all()

        if not keywords:
            await update.message.reply_text(
                "📝 You don't have any keywords yet.\n\n"
                "Add your first keyword with:\n"
                "/keyword_add <keyword>"
            )
            return

        keyword_list = "\n".join([f"• {kw.keyword}" for kw in keywords])

        await update.message.reply_text(
            f"📝 **Your Keywords ({len(keywords)}):**\n\n{keyword_list}\n\n"
            f"Add more: /keyword_add <keyword>\n"
            f"Remove: /keyword_delete <keyword>"
        )

    finally:
        db.close()


async def schedule_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /schedule command"""
    db = get_db()
    try:
        user = get_or_create_user(db, update.effective_user)

        if not context.args:
            await update.message.reply_text(
                "❌ Please provide a time.\n\n"
                "Usage: /schedule <time> [num]\n"
                "Examples:\n"
                "  /schedule 9:00\n"
                "  /schedule 18:30 10"
            )
            return

        # Parse time
        time_str = context.args[0]
        try:
            # Validate time format
            hour, minute = time_str.split(':')
            hour = int(hour)
            minute = int(minute)
            if not (0 <= hour <= 23 and 0 <= minute <= 59):
                raise ValueError
        except:
            await update.message.reply_text(
                "❌ Invalid time format. Use HH:MM (e.g., 9:00 or 18:30)"
            )
            return

        # Parse paper limit (default: 5)
        paper_limit = 5
        if len(context.args) > 1:
            try:
                paper_limit = int(context.args[1])
                if paper_limit < 1 or paper_limit > 20:
                    await update.message.reply_text(
                        "❌ Paper limit must be between 1 and 20"
                    )
                    return
            except ValueError:
                await update.message.reply_text(
                    "❌ Invalid paper limit. Must be a number."
                )
                return

        # Get timezone from Telegram user (auto-detect)
        # Note: Telegram doesn't provide timezone directly, we'll use UTC for now
        # In production, you might want to ask user or use a timezone detection service
        timezone = "UTC"

        # Check if schedule exists
        schedule = db.query(Schedule).filter(Schedule.user_id == user.id).first()

        if schedule:
            # Update existing schedule
            schedule.time = time_str
            schedule.paper_limit = paper_limit
            schedule.timezone = timezone
            schedule.is_active = True
            action = "updated"
        else:
            # Create new schedule
            schedule = Schedule(
                user_id=user.id,
                time=time_str,
                paper_limit=paper_limit,
                timezone=timezone,
                is_active=True,
                created_at=datetime.utcnow()
            )
            db.add(schedule)
            action = "created"

        db.commit()

        # Log activity
        log_activity(db, user.id, 'schedule_update', {
            'time': time_str,
            'paper_limit': paper_limit,
            'timezone': timezone
        })

        await update.message.reply_text(
            f"✅ Schedule {action}!\n\n"
            f"⏰ Time: {time_str} ({timezone})\n"
            f"📄 Papers per day: {paper_limit}\n\n"
            f"You'll receive daily paper recommendations at this time."
        )

    finally:
        db.close()


async def remove_schedule_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /removeSchedule command"""
    db = get_db()
    try:
        user = get_or_create_user(db, update.effective_user)

        schedule = db.query(Schedule).filter(Schedule.user_id == user.id).first()

        if not schedule:
            await update.message.reply_text(
                "ℹ️ You don't have an active schedule."
            )
            return

        db.delete(schedule)
        db.commit()

        # Log activity
        log_activity(db, user.id, 'schedule_remove')

        await update.message.reply_text(
            "✅ Schedule removed.\n\n"
            "You won't receive automatic notifications anymore.\n"
            "You can still use /latest to get papers anytime."
        )

    finally:
        db.close()


async def latest_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /latest command"""
    db = get_db()
    try:
        user = get_or_create_user(db, update.effective_user)

        # Check if user has keywords
        keywords = db.query(Keyword).filter(Keyword.user_id == user.id).all()

        if not keywords:
            await update.message.reply_text(
                "❌ You need to add keywords first!\n\n"
                "Add keywords with: /keyword_add <keyword>"
            )
            return

        # Import here to avoid circular dependency
        from services.paper_matcher import fetch_papers_for_user, get_user_papers

        # Get user's schedule to determine paper limit, default to 5
        schedule = db.query(Schedule).filter(Schedule.user_id == user.id).first()
        paper_limit = schedule.paper_limit if schedule else 5

        # Check how many unnotified papers are available for this user
        available_papers = get_user_papers(db, user.id, limit=100, only_unnotified=True)
        available_count = len(available_papers)

        logger.info(f"User {user.id} has {available_count} unnotified papers, needs {paper_limit}")

        # If not enough papers, fetch more specifically for this user
        if available_count < paper_limit:
            await update.message.reply_text(
                f"🔍 Found {available_count} papers in database, fetching more from arXiv and other sources...\n"
                "This may take a moment..."
            )

            try:
                # Fetch 20 new papers specifically for this user
                fetch_papers_for_user(db, user.id, days_back=7, max_papers=20)
                logger.info(f"Fetched new papers for user {user.id}")

                # Refresh the available papers count
                available_papers = get_user_papers(db, user.id, limit=100, only_unnotified=True)
                new_count = len(available_papers)
                logger.info(f"After fetching: user {user.id} now has {new_count} unnotified papers")

            except Exception as e:
                logger.error(f"Error fetching papers: {e}")
                import traceback
                traceback.print_exc()
                await update.message.reply_text(
                    "⚠️ Had some issues fetching new papers, but will show you what we have..."
                )
        else:
            await update.message.reply_text(
                f"📚 Sending {paper_limit} papers from our collection..."
            )

        # Send latest papers
        logger.info(f"Attempting to send papers to user {user.id}, limit={paper_limit}")
        success = await send_latest_papers(db, user.id, limit=paper_limit)
        logger.info(f"send_latest_papers returned: {success}")

        if not success:
            logger.error(f"Failed to send papers to user {user.id}")
            await update.message.reply_text(
                "❌ Sorry, couldn't send papers right now. Please try again later."
            )
        else:
            logger.info(f"Successfully sent papers to user {user.id}")

    finally:
        db.close()


async def discuss_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /discuss command"""
    db = get_db()
    try:
        user = get_or_create_user(db, update.effective_user)

        if not context.args:
            await update.message.reply_text(
                "❌ Please provide a paper ID.\n\n"
                "Usage: /discuss <paper_id>\n"
                "Or: /discuss <paper_id> <your question>"
            )
            return

        try:
            paper_id = int(context.args[0])
        except ValueError:
            await update.message.reply_text("❌ Invalid paper ID. Must be a number.")
            return

        # Get paper from database
        paper = db.query(Paper).filter(Paper.id == paper_id).first()

        if not paper:
            await update.message.reply_text(f"❌ Paper not found with ID: {paper_id}")
            return

        # Get user question if provided
        user_question = None
        if len(context.args) > 1:
            user_question = " ".join(context.args[1:])

        # Set user's current discussing paper
        user.current_discussing_paper_id = paper_id
        db.commit()

        # Show typing indicator
        await update.message.reply_text("💬 Analyzing paper...")

        # Get LLM response
        try:
            # Get conversation history for this paper
            history = db.query(Discussion).filter(
                Discussion.user_id == user.id,
                Discussion.paper_id == paper_id
            ).order_by(Discussion.created_at).all()

            # Build messages for LLM
            messages = []
            for msg in history[-10:]:  # Last 10 messages for context
                messages.append({
                    "role": msg.role,
                    "content": msg.content
                })

            # Add current question
            if user_question:
                current_question = user_question
            else:
                current_question = "Please provide a brief summary of this paper, highlighting its main contributions and key findings."

            response = llm_discuss_paper(
                paper_title=paper.title,
                paper_abstract=paper.abstract or "No abstract available",
                paper_authors=paper.authors,
                user_question=current_question,
                conversation_history=messages
            )

            # Save user question to history
            user_msg = Discussion(
                user_id=user.id,
                paper_id=paper_id,
                role="user",
                content=current_question
            )
            db.add(user_msg)

            # Save assistant response to history
            assistant_msg = Discussion(
                user_id=user.id,
                paper_id=paper_id,
                role="assistant",
                content=response
            )
            db.add(assistant_msg)
            db.commit()

            # Send response (without parse_mode to avoid Markdown parsing errors)
            message = f"📄 {paper.title}\n\n{response}\n\n"
            message += f"🔗 Read full paper: {paper.url}\n\n"
            message += "💡 You can continue asking questions about this paper. Just send your message.\n"
            message += "Use /end_discuss to stop discussing."

            await update.message.reply_text(message)

            # Log activity
            log_activity(db, user.id, 'discuss_paper', {
                'paper_id': paper_id,
                'has_question': user_question is not None
            })

        except Exception as e:
            logger.error(f"LLM error: {e}")
            import traceback
            traceback.print_exc()
            await update.message.reply_text(
                "❌ Sorry, I couldn't process your request. Please try again later."
            )

    finally:
        db.close()


async def end_discuss_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /end_discuss command"""
    db = get_db()
    try:
        user = get_or_create_user(db, update.effective_user)

        if not user.current_discussing_paper_id:
            await update.message.reply_text(
                "ℹ️ You're not currently discussing any paper."
            )
            return

        # Get paper info
        paper = db.query(Paper).filter(Paper.id == user.current_discussing_paper_id).first()
        paper_title = paper.title if paper else f"Paper #{user.current_discussing_paper_id}"

        # Clear current discussing paper
        user.current_discussing_paper_id = None
        db.commit()

        # Log activity
        log_activity(db, user.id, 'end_discuss')

        await update.message.reply_text(
            f"✅ Ended discussion about:\n{paper_title}\n\n"
            "You can start a new discussion anytime with /discuss <paper_id>"
        )

    finally:
        db.close()


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle regular text messages (for continuing discussion)"""
    db = get_db()
    try:
        user = get_or_create_user(db, update.effective_user)

        # Check if user is currently discussing a paper
        if not user.current_discussing_paper_id:
            await update.message.reply_text(
                "👋 Hi! Use /help to see available commands.\n\n"
                "To discuss a paper, use: /discuss <paper_id>"
            )
            return

        # Get the paper being discussed
        paper = db.query(Paper).filter(Paper.id == user.current_discussing_paper_id).first()

        if not paper:
            # Paper not found, clear the discussion state
            user.current_discussing_paper_id = None
            db.commit()
            await update.message.reply_text(
                "❌ The paper you were discussing is no longer available.\n"
                "Use /discuss <paper_id> to start a new discussion."
            )
            return

        user_question = update.message.text

        # Show typing indicator
        await update.message.reply_text("💬 Thinking...")

        try:
            # Get conversation history for this paper
            history = db.query(Discussion).filter(
                Discussion.user_id == user.id,
                Discussion.paper_id == user.current_discussing_paper_id
            ).order_by(Discussion.created_at).all()

            # Build messages for LLM
            messages = []
            for msg in history[-10:]:  # Last 10 messages for context
                messages.append({
                    "role": msg.role,
                    "content": msg.content
                })

            response = llm_discuss_paper(
                paper_title=paper.title,
                paper_abstract=paper.abstract or "No abstract available",
                paper_authors=paper.authors,
                user_question=user_question,
                conversation_history=messages
            )

            # Save user question to history
            user_msg = Discussion(
                user_id=user.id,
                paper_id=user.current_discussing_paper_id,
                role="user",
                content=user_question
            )
            db.add(user_msg)

            # Save assistant response to history
            assistant_msg = Discussion(
                user_id=user.id,
                paper_id=user.current_discussing_paper_id,
                role="assistant",
                content=response
            )
            db.add(assistant_msg)
            db.commit()

            # Send response
            message = f"{response}\n\n"
            message += "💡 Continue asking or use /end_discuss to stop."

            await update.message.reply_text(message)

            # Log activity
            log_activity(db, user.id, 'continue_discuss', {
                'paper_id': user.current_discussing_paper_id
            })

        except Exception as e:
            logger.error(f"LLM error in continue discussion: {e}")
            import traceback
            traceback.print_exc()
            await update.message.reply_text(
                "❌ Sorry, I couldn't process your request. Please try again later."
            )

    finally:
        db.close()


async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle errors"""
    logger.error(f"Update {update} caused error {context.error}")

    if update and update.effective_message:
        await update.effective_message.reply_text(
            "❌ An error occurred. Please try again later."
        )


def start_bot():
    """Start the Telegram bot"""
    logger.info("Starting Telegram bot...")

    # Create application
    application = Application.builder().token(settings.telegram_bot_token).build()

    # Add command handlers
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("keyword_add", keyword_add_command))
    application.add_handler(CommandHandler("keyword_delete", keyword_delete_command))
    application.add_handler(CommandHandler("keyword_list", keyword_list_command))
    application.add_handler(CommandHandler("schedule", schedule_command))
    application.add_handler(CommandHandler("remove_schedule", remove_schedule_command))
    application.add_handler(CommandHandler("latest", latest_command))
    application.add_handler(CommandHandler("discuss", discuss_command))
    application.add_handler(CommandHandler("end_discuss", end_discuss_command))

    # Add message handler for continuing discussions (must be after command handlers)
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    # Add error handler
    application.add_error_handler(error_handler)

    # Start bot
    logger.info("Bot is running...")
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    start_bot()
