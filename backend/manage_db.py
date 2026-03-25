"""
Database management utilities
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from config.database import SessionLocal, engine, Base
from models import User, Keyword, Paper, UserPaper, Schedule, Notification, ActivityLog
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def show_stats():
    """Show database statistics"""
    db = SessionLocal()

    try:
        logger.info("\n" + "=" * 60)
        logger.info("Database Statistics")
        logger.info("=" * 60)

        users_count = db.query(User).count()
        keywords_count = db.query(Keyword).count()
        papers_count = db.query(Paper).count()
        schedules_count = db.query(Schedule).count()
        notifications_count = db.query(Notification).count()
        activities_count = db.query(ActivityLog).count()

        logger.info(f"\nUsers: {users_count}")
        logger.info(f"Keywords: {keywords_count}")
        logger.info(f"Papers: {papers_count}")
        logger.info(f"Schedules: {schedules_count}")
        logger.info(f"Notifications: {notifications_count}")
        logger.info(f"Activity Logs: {activities_count}")

        # Show users
        if users_count > 0:
            logger.info("\nUsers:")
            users = db.query(User).all()
            for user in users:
                logger.info(f"  - {user.first_name} {user.last_name} (@{user.username}) - {'Admin' if user.is_admin else 'User'}")

    finally:
        db.close()


def reset_database():
    """Reset database (drop all tables and recreate)"""
    response = input("\n⚠️  WARNING: This will delete ALL data! Are you sure? [y/N]: ")

    if response.lower() != 'y':
        logger.info("Reset cancelled.")
        return

    logger.info("\nDropping all tables...")
    Base.metadata.drop_all(bind=engine)

    logger.info("Creating tables...")
    Base.metadata.create_all(bind=engine)

    logger.info("✅ Database reset complete!")


def list_users():
    """List all users"""
    db = SessionLocal()

    try:
        users = db.query(User).all()

        if not users:
            logger.info("\nNo users found.")
            return

        logger.info("\n" + "=" * 60)
        logger.info("Users")
        logger.info("=" * 60)

        for user in users:
            logger.info(f"\nID: {user.id}")
            logger.info(f"Name: {user.first_name} {user.last_name}")
            logger.info(f"Username: @{user.username}")
            logger.info(f"Telegram ID: {user.telegram_chat_id}")
            logger.info(f"Role: {'Admin' if user.is_admin else 'User'}")
            logger.info(f"Created: {user.created_at}")

            # Count keywords
            keyword_count = db.query(Keyword).filter(Keyword.user_id == user.id).count()
            logger.info(f"Keywords: {keyword_count}")

            # Check schedule
            schedule = db.query(Schedule).filter(Schedule.user_id == user.id).first()
            if schedule:
                logger.info(f"Schedule: {schedule.time} ({schedule.paper_limit} papers)")

    finally:
        db.close()


def make_admin():
    """Make a user admin"""
    db = SessionLocal()

    try:
        telegram_id = input("\nEnter Telegram Chat ID: ")

        try:
            telegram_id = int(telegram_id)
        except ValueError:
            logger.error("Invalid Telegram ID")
            return

        user = db.query(User).filter(User.telegram_chat_id == telegram_id).first()

        if not user:
            logger.error(f"User with Telegram ID {telegram_id} not found")
            return

        user.is_admin = True
        db.commit()

        logger.info(f"✅ {user.first_name} {user.last_name} is now an admin!")

    finally:
        db.close()


def backup_database():
    """Create a backup of the database"""
    import shutil
    from datetime import datetime

    db_path = "./database/papers.db"
    if not os.path.exists(db_path):
        logger.error("Database file not found!")
        return

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_path = f"./database/papers_backup_{timestamp}.db"

    shutil.copy2(db_path, backup_path)
    logger.info(f"✅ Database backed up to: {backup_path}")


def main():
    """Main menu"""
    while True:
        print("\n" + "=" * 60)
        print("Database Management")
        print("=" * 60)
        print("\n1. Show statistics")
        print("2. List users")
        print("3. Make user admin")
        print("4. Backup database")
        print("5. Reset database (⚠️  DANGER)")
        print("6. Exit")

        choice = input("\nSelect option: ")

        if choice == '1':
            show_stats()
        elif choice == '2':
            list_users()
        elif choice == '3':
            make_admin()
        elif choice == '4':
            backup_database()
        elif choice == '5':
            reset_database()
        elif choice == '6':
            print("\nGoodbye!")
            break
        else:
            print("Invalid option")


if __name__ == "__main__":
    main()
