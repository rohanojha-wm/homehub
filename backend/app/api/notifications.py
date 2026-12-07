"""Notification API endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel

from app.core.database import get_db
from app.models.models import (
    UserPushSubscription,
    UserNotificationPreferences,
    TaskReminderConfig,
    NotificationHistory,
    ScheduledReminder,
)
from app.api.auth import get_current_user
from app.models.models import User
from app.services.notification import (
    get_notification_preferences,
    register_push_subscription,
    get_user_subscriptions,
)

router = APIRouter(prefix="/api/notifications", tags=["notifications"])


# --- Schemas ---
class PushSubscriptionRequest(BaseModel):
    endpoint: str
    keys: dict  # {"p256dh": "...", "auth": "..."}
    device_name: Optional[str] = None


class NotificationPreferencesResponse(BaseModel):
    push_enabled: bool
    task_reminders_enabled: bool
    overdue_reminders_enabled: bool
    daily_summary_enabled: bool
    summary_time: str
    default_reminder_timing: str
    overdue_interval_minutes: int

    class Config:
        from_attributes = True


class NotificationPreferencesUpdate(BaseModel):
    push_enabled: Optional[bool] = None
    task_reminders_enabled: Optional[bool] = None
    overdue_reminders_enabled: Optional[bool] = None
    daily_summary_enabled: Optional[bool] = None
    summary_time: Optional[str] = None
    default_reminder_timing: Optional[str] = None
    overdue_interval_minutes: Optional[int] = None


class SubscriptionResponse(BaseModel):
    id: int
    device_name: Optional[str]
    is_active: bool
    created_at: str

    class Config:
        from_attributes = True


class ReminderConfigResponse(BaseModel):
    task_id: int
    reminders_enabled: bool
    timing: str
    notify_all_members: bool

    class Config:
        from_attributes = True


class ReminderConfigUpdate(BaseModel):
    reminders_enabled: Optional[bool] = None
    timing: Optional[str] = None
    notify_all_members: Optional[bool] = None


class VapidPublicKeyResponse(BaseModel):
    public_key: str


# --- Endpoints ---
@router.get("/vapid-public-key", response_model=VapidPublicKeyResponse)
def get_vapid_public_key():
    """Get VAPID public key for push subscription."""
    from app.core.config import settings
    return VapidPublicKeyResponse(public_key=settings.VAPID_PUBLIC_KEY)


@router.post("/subscribe", response_model=SubscriptionResponse, status_code=status.HTTP_201_CREATED)
def subscribe_to_push(
    request: PushSubscriptionRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Register a push subscription for the current user."""
    if "p256dh" not in request.keys or "auth" not in request.keys:
        raise HTTPException(status_code=400, detail="Invalid subscription keys")
    
    sub = register_push_subscription(
        db=db,
        user_id=current_user.id,
        endpoint=request.endpoint,
        p256dh_key=request.keys["p256dh"],
        auth_secret=request.keys["auth"],
        device_name=request.device_name,
    )
    
    return SubscriptionResponse(
        id=sub.id,
        device_name=sub.device_name,
        is_active=sub.is_active,
        created_at=sub.created_at.isoformat(),
    )


@router.get("/subscriptions", response_model=List[SubscriptionResponse])
def list_subscriptions(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List all push subscriptions for the current user."""
    subs = get_user_subscriptions(db, current_user.id)
    return [
        SubscriptionResponse(
            id=s.id,
            device_name=s.device_name,
            is_active=s.is_active,
            created_at=s.created_at.isoformat(),
        )
        for s in subs
    ]


@router.delete("/subscriptions/{subscription_id}", status_code=status.HTTP_204_NO_CONTENT)
def unsubscribe(
    subscription_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Remove a push subscription."""
    sub = db.query(UserPushSubscription).filter(
        UserPushSubscription.id == subscription_id,
        UserPushSubscription.user_id == current_user.id,
    ).first()
    
    if not sub:
        raise HTTPException(status_code=404, detail="Subscription not found")
    
    sub.is_active = False
    db.commit()


@router.get("/preferences", response_model=NotificationPreferencesResponse)
def get_preferences(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get notification preferences for the current user."""
    prefs = get_notification_preferences(db, current_user.id)
    return NotificationPreferencesResponse(
        push_enabled=prefs.push_enabled,
        task_reminders_enabled=prefs.task_reminders_enabled,
        overdue_reminders_enabled=prefs.overdue_reminders_enabled,
        daily_summary_enabled=prefs.daily_summary_enabled,
        summary_time=prefs.summary_time,
        default_reminder_timing=prefs.default_reminder_timing.value,
        overdue_interval_minutes=prefs.overdue_interval_minutes,
    )


@router.put("/preferences", response_model=NotificationPreferencesResponse)
def update_preferences(
    update: NotificationPreferencesUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Update notification preferences for the current user."""
    prefs = get_notification_preferences(db, current_user.id)
    
    if update.push_enabled is not None:
        prefs.push_enabled = update.push_enabled
    if update.task_reminders_enabled is not None:
        prefs.task_reminders_enabled = update.task_reminders_enabled
    if update.overdue_reminders_enabled is not None:
        prefs.overdue_reminders_enabled = update.overdue_reminders_enabled
    if update.daily_summary_enabled is not None:
        prefs.daily_summary_enabled = update.daily_summary_enabled
    if update.summary_time is not None:
        prefs.summary_time = update.summary_time
    if update.default_reminder_timing is not None:
        from app.models.models import ReminderTiming
        prefs.default_reminder_timing = ReminderTiming(update.default_reminder_timing)
    if update.overdue_interval_minutes is not None:
        prefs.overdue_interval_minutes = update.overdue_interval_minutes
    
    db.commit()
    db.refresh(prefs)
    
    return NotificationPreferencesResponse(
        push_enabled=prefs.push_enabled,
        task_reminders_enabled=prefs.task_reminders_enabled,
        overdue_reminders_enabled=prefs.overdue_reminders_enabled,
        daily_summary_enabled=prefs.daily_summary_enabled,
        summary_time=prefs.summary_time,
        default_reminder_timing=prefs.default_reminder_timing.value,
        overdue_interval_minutes=prefs.overdue_interval_minutes,
    )


@router.get("/task-config/{task_id}", response_model=ReminderConfigResponse)
def get_task_reminder_config(
    task_id: int,
    db: Session = Depends(get_db),
    _=Depends(get_current_user),
):
    """Get reminder configuration for a task."""
    config = db.query(TaskReminderConfig).filter(
        TaskReminderConfig.task_id == task_id
    ).first()
    
    if not config:
        raise HTTPException(status_code=404, detail="Reminder config not found")
    
    return ReminderConfigResponse(
        task_id=config.task_id,
        reminders_enabled=config.reminders_enabled,
        timing=config.timing.value,
        notify_all_members=config.notify_all_members,
    )


@router.put("/task-config/{task_id}", response_model=ReminderConfigResponse)
def update_task_reminder_config(
    task_id: int,
    update: ReminderConfigUpdate,
    db: Session = Depends(get_db),
    _=Depends(get_current_user),
):
    """Update reminder configuration for a task."""
    config = db.query(TaskReminderConfig).filter(
        TaskReminderConfig.task_id == task_id
    ).first()
    
    if not config:
        config = TaskReminderConfig(task_id=task_id)
        db.add(config)
    
    if update.reminders_enabled is not None:
        config.reminders_enabled = update.reminders_enabled
    if update.timing is not None:
        from app.models.models import ReminderTiming
        config.timing = ReminderTiming(update.timing)
    if update.notify_all_members is not None:
        config.notify_all_members = update.notify_all_members
    
    db.commit()
    db.refresh(config)
    
    # Reschedule reminders (don't fail if this errors)
    try:
        from app.services.notification import reschedule_reminders_for_task
        reschedule_reminders_for_task(db, task_id)
    except Exception as e:
        # Log but don't fail the request
        import logging
        logging.warning(f"Failed to reschedule reminders for task {task_id}: {e}")
    
    return ReminderConfigResponse(
        task_id=config.task_id,
        reminders_enabled=config.reminders_enabled,
        timing=config.timing.value,
        notify_all_members=config.notify_all_members,
    )


@router.get("/history")
def get_notification_history(
    limit: int = 50,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get notification history for the current user."""
    history = db.query(NotificationHistory).filter(
        NotificationHistory.user_id == current_user.id
    ).order_by(NotificationHistory.created_at.desc()).limit(limit).all()
    
    return [
        {
            "id": h.id,
            "notification_type": h.notification_type.value,
            "status": h.status.value,
            "scheduled_for": h.scheduled_for.isoformat(),
            "sent_at": h.sent_at.isoformat() if h.sent_at else None,
            "error_message": h.error_message,
        }
        for h in history
    ]
