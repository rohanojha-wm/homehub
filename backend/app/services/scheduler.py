"""Background scheduler for processing reminders."""
import logging
from datetime import datetime, timedelta
from typing import Optional

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger

from app.core.database import SessionLocal
from app.core.config import settings
from app.services.notification import (
    get_due_reminders,
    mark_notification_sent,
    get_notification_preferences,
)
from app.services.push import send_reminder_to_user
from app.models.models import NotificationStatus

logger = logging.getLogger(__name__)

scheduler: Optional[BackgroundScheduler] = None


def process_due_reminders():
    """Process all reminders that are due to be sent."""
    db = SessionLocal()
    try:
        reminders = get_due_reminders(db)
        
        for reminder in reminders:
            # Check if user has notifications enabled
            prefs = get_notification_preferences(db, reminder.user_id)
            
            if not prefs.push_enabled:
                reminder.status = NotificationStatus.CANCELLED
                db.commit()
                continue
            
            if reminder.reminder_type.value == "task_reminder" and not prefs.task_reminders_enabled:
                reminder.status = NotificationStatus.CANCELLED
                db.commit()
                continue
            
            # Send the notification
            success = send_reminder_to_user(db, reminder)
            
            if success:
                mark_notification_sent(db, reminder)
                logger.info(f"Sent {reminder.reminder_type.value} reminder to user {reminder.user_id}")
            else:
                reminder.status = NotificationStatus.FAILED
                db.commit()
                logger.warning(f"Failed to send reminder {reminder.id}")
    
    except Exception as e:
        logger.error(f"Error processing reminders: {e}")
        db.rollback()
    finally:
        db.close()


def start_scheduler():
    """Start the background reminder scheduler."""
    global scheduler
    
    if scheduler and scheduler.running:
        logger.warning("Scheduler already running")
        return
    
    if not settings.SCHEDULER_ENABLED:
        logger.info("Scheduler disabled by configuration")
        return
    
    scheduler = BackgroundScheduler()
    
    # Process reminders every SCHEDULER_INTERVAL_SECONDS
    scheduler.add_job(
        process_due_reminders,
        trigger=IntervalTrigger(seconds=settings.SCHEDULER_INTERVAL_SECONDS),
        id="reminder_processor",
        name="Process due reminders",
        replace_existing=True,
    )
    
    scheduler.start()
    logger.info(f"Reminder scheduler started (interval: {settings.SCHEDULER_INTERVAL_SECONDS}s)")


def stop_scheduler():
    """Stop the background scheduler."""
    global scheduler
    
    if scheduler and scheduler.running:
        scheduler.shutdown()
        logger.info("Reminder scheduler stopped")
