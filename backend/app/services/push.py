"""Push notification sender using Web Push API."""
import json
from typing import List, Optional

from sqlalchemy.orm import Session
from pywebpush import webpush, WebPushException

from app.models.models import (
    UserPushSubscription,
    ScheduledReminder,
    TaskOccurrence,
    Task,
    User,
    FamilyMember,
    NotificationType,
)
from app.core.config import settings


def send_push_notification(subscription: UserPushSubscription, payload: dict) -> bool:
    """Send a push notification to a specific subscription."""
    try:
        webpush(
            subscription_info={
                "endpoint": subscription.endpoint,
                "keys": {
                    "p256dh": subscription.p256dh_key,
                    "auth": subscription.auth_secret,
                },
            },
            data=json.dumps(payload),
            vapid_private_key=settings.VAPID_PRIVATE_KEY,
            vapid_claims={"sub": settings.VAPID_SUBJECT},
        )
        return True
    except WebPushException as e:
        # Handle expired or invalid subscriptions
        if e.response and e.response.status_code in [404, 410]:
            subscription.is_active = False
        return False
    except Exception:
        return False


def build_task_reminder_payload(occurrence: TaskOccurrence, task: Task) -> dict:
    """Build notification payload for a task reminder."""
    return {
        "type": "task_reminder",
        "title": f"Reminder: {task.title}",
        "body": f"Due at {occurrence.due_at.strftime('%I:%M %p') if occurrence.due_at else 'today'}",
        "occurrenceId": occurrence.id,
        "taskId": task.id,
        "icon": "/icon-192.png",
        "badge": "/badge-72.png",
        "tag": f"task-{occurrence.id}",
        "requireInteraction": False,
    }


def build_overdue_payload(occurrence: TaskOccurrence, task: Task) -> dict:
    """Build notification payload for an overdue task."""
    return {
        "type": "overdue_reminder",
        "title": f"Overdue: {task.title}",
        "body": "This task is past its due time",
        "occurrenceId": occurrence.id,
        "taskId": task.id,
        "icon": "/icon-192.png",
        "badge": "/badge-72.png",
        "tag": f"overdue-{occurrence.id}",
        "requireInteraction": True,
    }


def build_daily_summary_payload(tasks: List[dict]) -> dict:
    """Build notification payload for daily summary."""
    task_list = "\n".join([f"• {t['title']} — {t['status']}" for t in tasks[:5]])
    if len(tasks) > 5:
        task_list += f"\n... and {len(tasks) - 5} more"
    
    return {
        "type": "daily_summary",
        "title": "HomeHub — Today's Tasks",
        "body": task_list or "No tasks scheduled for today",
        "icon": "/icon-192.png",
        "badge": "/badge-72.png",
        "tag": "daily-summary",
        "requireInteraction": False,
    }


def send_reminder_to_user(db: Session, scheduled_reminder: ScheduledReminder) -> bool:
    """Send a reminder notification to a user across all their devices."""
    subscriptions = db.query(UserPushSubscription).filter(
        UserPushSubscription.user_id == scheduled_reminder.user_id,
        UserPushSubscription.is_active == True,
    ).all()
    
    if not subscriptions:
        return False
    
    # Build payload based on reminder type
    if scheduled_reminder.reminder_type == NotificationType.TASK_REMINDER:
        occurrence = db.query(TaskOccurrence).filter(
            TaskOccurrence.id == scheduled_reminder.occurrence_id
        ).first()
        if not occurrence:
            return False
        
        task = db.query(Task).filter(Task.id == occurrence.task_id).first()
        if not task:
            return False
        
        payload = build_task_reminder_payload(occurrence, task)
    
    elif scheduled_reminder.reminder_type == NotificationType.DAILY_SUMMARY:
        # Build daily summary
        from app.services.recurrence import get_today_occurrences
        from app.models.models import OccurrenceStatus
        
        occurrences = get_today_occurrences(db)
        tasks_data = []
        for occ in occurrences:
            task = db.query(Task).filter(Task.id == occ.task_id).first()
            if task:
                status = "✓ Completed" if occ.status == OccurrenceStatus.COMPLETED else "Pending"
                tasks_data.append({"title": task.title, "status": status})
        
        payload = build_daily_summary_payload(tasks_data)
    
    else:
        return False
    
    # Send to all user's devices
    success = False
    for sub in subscriptions:
        if send_push_notification(sub, payload):
            success = True
            sub.last_delivery_at = db.func.now()
    
    if success:
        db.commit()
    
    return success
