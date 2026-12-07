"""Notification service for managing push notifications and reminders."""
import json
from datetime import datetime, timedelta, timezone
from typing import List, Optional

from sqlalchemy.orm import Session

from app.models.models import (
    UserPushSubscription,
    TaskReminderConfig,
    UserNotificationPreferences,
    ScheduledReminder,
    NotificationHistory,
    TaskOccurrence,
    Task,
    User,
    FamilyMember,
    OccurrenceStatus,
    NotificationType,
    NotificationStatus,
    ReminderTiming,
)
from app.core.config import settings

import pytz


def get_household_tz():
    return pytz.timezone(settings.HOUSEHOLD_TIMEZONE)


def get_notification_preferences(db: Session, user_id: int) -> UserNotificationPreferences:
    """Get or create notification preferences for a user."""
    prefs = db.query(UserNotificationPreferences).filter(
        UserNotificationPreferences.user_id == user_id
    ).first()
    
    if not prefs:
        prefs = UserNotificationPreferences(user_id=user_id)
        db.add(prefs)
        db.commit()
        db.refresh(prefs)
    
    return prefs


def register_push_subscription(
    db: Session,
    user_id: int,
    endpoint: str,
    p256dh_key: str,
    auth_secret: str,
    device_name: Optional[str] = None,
) -> UserPushSubscription:
    """Register or update a push subscription for a user."""
    sub = db.query(UserPushSubscription).filter(
        UserPushSubscription.user_id == user_id,
        UserPushSubscription.endpoint == endpoint,
    ).first()
    
    if sub:
        sub.p256dh_key = p256dh_key
        sub.auth_secret = auth_secret
        sub.device_name = device_name
        sub.is_active = True
    else:
        sub = UserPushSubscription(
            user_id=user_id,
            endpoint=endpoint,
            p256dh_key=p256dh_key,
            auth_secret=auth_secret,
            device_name=device_name,
            is_active=True,
        )
        db.add(sub)
    
    db.commit()
    db.refresh(sub)
    return sub


def get_user_subscriptions(db: Session, user_id: int) -> List[UserPushSubscription]:
    """Get all active push subscriptions for a user."""
    return db.query(UserPushSubscription).filter(
        UserPushSubscription.user_id == user_id,
        UserPushSubscription.is_active == True,
    ).all()


def schedule_reminders_for_occurrence(db: Session, occurrence: TaskOccurrence) -> List[ScheduledReminder]:
    """Schedule reminders for a task occurrence based on task reminder config."""
    task = db.query(Task).filter(Task.id == occurrence.task_id).first()
    if not task:
        return []
    
    # Get or create reminder config for this task
    reminder_config = db.query(TaskReminderConfig).filter(
        TaskReminderConfig.task_id == task.id
    ).first()
    
    if not reminder_config or not reminder_config.reminders_enabled:
        return []
    
    # Determine recipients
    recipients = _get_recipients_for_task(db, task)
    
    # Calculate reminder times
    if not occurrence.due_at:
        # If no due time, use start of day
        tz = get_household_tz()
        scheduled_date = datetime.strptime(occurrence.scheduled_date, "%Y-%m-%d")
        due_at = scheduled_date.replace(hour=9, minute=0, tzinfo=tz)  # Default 9 AM
    else:
        due_at = occurrence.due_at
    
    scheduled = []
    timing = reminder_config.timing
    
    # Calculate reminder time based on configured timing
    if timing == ReminderTiming.AT_DUE_TIME:
        reminder_time = due_at
    elif timing == ReminderTiming.ONE_HOUR_BEFORE:
        reminder_time = due_at - timedelta(hours=1)
    elif timing == ReminderTiming.ONE_DAY_BEFORE:
        reminder_time = due_at - timedelta(days=1)
    else:
        reminder_time = due_at
    
    # Only schedule if reminder time is in the future
    now = datetime.now(get_household_tz())
    if reminder_time <= now:
        return []
    
    # Create scheduled reminder for each recipient
    for user_id in recipients:
        # Check if already scheduled (idempotent)
        existing = db.query(ScheduledReminder).filter(
            ScheduledReminder.occurrence_id == occurrence.id,
            ScheduledReminder.user_id == user_id,
            ScheduledReminder.timing == timing,
        ).first()
        
        if existing:
            continue
        
        scheduled_reminder = ScheduledReminder(
            occurrence_id=occurrence.id,
            user_id=user_id,
            reminder_type=NotificationType.TASK_REMINDER,
            timing=timing,
            scheduled_for=reminder_time,
            status=NotificationStatus.PENDING,
        )
        db.add(scheduled_reminder)
        scheduled.append(scheduled_reminder)
    
    if scheduled:
        db.commit()
        for sr in scheduled:
            db.refresh(sr)
    
    return scheduled


def _get_recipients_for_task(db: Session, task: Task) -> List[int]:
    """Determine which users should be notified for a task."""
    reminder_config = db.query(TaskReminderConfig).filter(
        TaskReminderConfig.task_id == task.id
    ).first()
    
    recipients = []
    
    if task.assignment_type.value == "individual" and task.assigned_member_id:
        # Notify assigned member
        user = db.query(User).filter(
            User.family_member_id == task.assigned_member_id
        ).first()
        if user:
            recipients.append(user.id)
    elif reminder_config and reminder_config.notify_all_members:
        # Notify all active household members
        users = db.query(User).filter(User.is_active == True).all()
        recipients = [u.id for u in users]
    elif task.assigned_member_id:
        # Notify assigned member for shared tasks if no specific config
        user = db.query(User).filter(
            User.family_member_id == task.assigned_member_id
        ).first()
        if user:
            recipients.append(user.id)
    
    return recipients


def cancel_reminders_for_occurrence(db: Session, occurrence_id: int):
    """Cancel all pending reminders for an occurrence."""
    db.query(ScheduledReminder).filter(
        ScheduledReminder.occurrence_id == occurrence_id,
        ScheduledReminder.status == NotificationStatus.PENDING,
    ).update({"status": NotificationStatus.CANCELLED})
    db.commit()


def reschedule_reminders_for_task(db: Session, task_id: int):
    """Reschedule all pending reminders for a task (e.g., when reminder config changes)."""
    # Cancel existing pending reminders
    occurrences = db.query(TaskOccurrence).filter(
        TaskOccurrence.task_id == task_id,
        TaskOccurrence.status == OccurrenceStatus.PENDING,
    ).all()
    
    for occ in occurrences:
        cancel_reminders_for_occurrence(db, occ.id)
        # Reschedule
        schedule_reminders_for_occurrence(db, occ)


def get_due_reminders(db: Session) -> List[ScheduledReminder]:
    """Get all reminders that are due to be sent."""
    now = datetime.now(get_household_tz())
    grace_cutoff = now - timedelta(minutes=settings.MISSED_REMINDER_GRACE_MINUTES)
    
    return db.query(ScheduledReminder).filter(
        ScheduledReminder.status == NotificationStatus.PENDING,
        ScheduledReminder.scheduled_for <= now,
        ScheduledReminder.scheduled_for >= grace_cutoff,
    ).all()


def create_daily_summaries(db: Session, summary_time: str):
    """Create daily summary notifications for users who have them enabled."""
    tz = get_household_tz()
    now = datetime.now(tz)
    hour, minute = map(int, summary_time.split(":"))
    
    # Schedule for today if time hasn't passed, otherwise tomorrow
    summary_dt = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
    if summary_dt <= now:
        summary_dt += timedelta(days=1)
    
    # Get users with daily summaries enabled
    prefs = db.query(UserNotificationPreferences).filter(
        UserNotificationPreferences.daily_summary_enabled == True,
        UserNotificationPreferences.summary_time == summary_time,
    ).all()
    
    for pref in prefs:
        # Check if already scheduled for today
        existing = db.query(ScheduledReminder).filter(
            ScheduledReminder.user_id == pref.user_id,
            ScheduledReminder.reminder_type == NotificationType.DAILY_SUMMARY,
            ScheduledReminder.scheduled_for >= summary_dt.replace(hour=0, minute=0),
            ScheduledReminder.scheduled_for < summary_dt.replace(hour=23, minute=59),
        ).first()
        
        if not existing:
            reminder = ScheduledReminder(
                user_id=pref.user_id,
                reminder_type=NotificationType.DAILY_SUMMARY,
                scheduled_for=summary_dt,
                status=NotificationStatus.PENDING,
            )
            db.add(reminder)
    
    db.commit()


def mark_notification_sent(db: Session, scheduled_reminder: ScheduledReminder):
    """Mark a scheduled reminder as sent and create history record."""
    scheduled_reminder.status = NotificationStatus.SENT
    scheduled_reminder.sent_at = datetime.now(timezone.utc)
    
    # Create dedupe key
    dedupe_key = f"{scheduled_reminder.occurrence_id}_{scheduled_reminder.user_id}_{scheduled_reminder.reminder_type.value}"
    
    history = NotificationHistory(
        scheduled_reminder_id=scheduled_reminder.id,
        occurrence_id=scheduled_reminder.occurrence_id,
        user_id=scheduled_reminder.user_id,
        notification_type=scheduled_reminder.reminder_type,
        dedupe_key=dedupe_key,
        status=NotificationStatus.SENT,
        scheduled_for=scheduled_reminder.scheduled_for,
        sent_at=scheduled_reminder.sent_at,
    )
    db.add(history)
    db.commit()
