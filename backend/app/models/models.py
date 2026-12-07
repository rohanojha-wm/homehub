from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Enum as SAEnum, Text, UniqueConstraint
from sqlalchemy.sql import func
import enum

from app.core.database import Base


class ReminderTiming(str, enum.Enum):
    AT_DUE_TIME = "at_due_time"
    ONE_HOUR_BEFORE = "one_hour_before"
    ONE_DAY_BEFORE = "one_day_before"


class UserRole(str, enum.Enum):
    ADMIN = "admin"
    MEMBER = "member"


class AssignmentType(str, enum.Enum):
    INDIVIDUAL = "individual"
    SHARED = "shared"


class RecurrenceType(str, enum.Enum):
    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"
    ANNUAL = "annual"


class OccurrenceStatus(str, enum.Enum):
    PENDING = "pending"
    COMPLETED = "completed"


class CompletionAction(str, enum.Enum):
    COMPLETED = "completed"
    UNDONE = "undone"


class NotificationType(str, enum.Enum):
    TASK_REMINDER = "task_reminder"
    OVERDUE_REMINDER = "overdue_reminder"
    DAILY_SUMMARY = "daily_summary"


class NotificationStatus(str, enum.Enum):
    PENDING = "pending"
    SENT = "sent"
    FAILED = "failed"
    CANCELLED = "cancelled"


class FamilyMember(Base):
    __tablename__ = "family_members"

    id = Column(Integer, primary_key=True, index=True)
    display_name = Column(String(100), nullable=False)
    avatar_color = Column(String(20), default="#6366f1")
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    family_member_id = Column(Integer, ForeignKey("family_members.id"), nullable=False)
    username = Column(String(100), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(SAEnum(UserRole), default=UserRole.MEMBER)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class Task(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    assignment_type = Column(SAEnum(AssignmentType), default=AssignmentType.INDIVIDUAL)
    assigned_member_id = Column(Integer, ForeignKey("family_members.id"), nullable=True)
    recurrence_type = Column(SAEnum(RecurrenceType), nullable=False)
    recurrence_config = Column(Text, nullable=False)  # JSON string
    due_time = Column(String(10), nullable=True)  # "HH:MM" format
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class TaskOccurrence(Base):
    __tablename__ = "task_occurrences"
    __table_args__ = (
        UniqueConstraint("task_id", "scheduled_date", name="uq_task_occurrence"),
    )

    id = Column(Integer, primary_key=True, index=True)
    task_id = Column(Integer, ForeignKey("tasks.id"), nullable=False)
    scheduled_date = Column(String(10), nullable=False, index=True)  # "YYYY-MM-DD"
    due_at = Column(DateTime(timezone=True), nullable=True)
    status = Column(SAEnum(OccurrenceStatus), default=OccurrenceStatus.PENDING)
    completed_by_user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class TaskCompletionHistory(Base):
    __tablename__ = "task_completion_history"

    id = Column(Integer, primary_key=True, index=True)
    task_occurrence_id = Column(Integer, ForeignKey("task_occurrences.id"), nullable=False)
    action = Column(SAEnum(CompletionAction), nullable=False)
    actor_user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())


class UserPushSubscription(Base):
    """Stores push subscription endpoints for user devices."""
    __tablename__ = "user_push_subscriptions"
    __table_args__ = (
        UniqueConstraint("user_id", "endpoint", name="uq_user_endpoint"),
    )

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    endpoint = Column(Text, nullable=False)
    p256dh_key = Column(String(255), nullable=False)
    auth_secret = Column(String(255), nullable=False)
    device_name = Column(String(100), nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    last_delivery_at = Column(DateTime(timezone=True), nullable=True)


class TaskReminderConfig(Base):
    """Per-task reminder configuration."""
    __tablename__ = "task_reminder_config"

    id = Column(Integer, primary_key=True, index=True)
    task_id = Column(Integer, ForeignKey("tasks.id"), nullable=False, unique=True)
    reminders_enabled = Column(Boolean, default=True)
    timing = Column(SAEnum(ReminderTiming), default=ReminderTiming.AT_DUE_TIME)
    notify_all_members = Column(Boolean, default=False)  # For shared tasks
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class UserNotificationPreferences(Base):
    """Per-user notification settings."""
    __tablename__ = "user_notification_preferences"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, unique=True)
    push_enabled = Column(Boolean, default=True)
    task_reminders_enabled = Column(Boolean, default=True)
    overdue_reminders_enabled = Column(Boolean, default=True)
    daily_summary_enabled = Column(Boolean, default=False)
    summary_time = Column(String(5), default="08:00")  # "HH:MM" format
    default_reminder_timing = Column(SAEnum(ReminderTiming), default=ReminderTiming.AT_DUE_TIME)
    overdue_interval_minutes = Column(Integer, default=60)  # How often to send overdue reminders
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class ScheduledReminder(Base):
    """Scheduled reminder instances (one per occurrence per recipient)."""
    __tablename__ = "scheduled_reminders"
    __table_args__ = (
        UniqueConstraint("occurrence_id", "user_id", "timing", name="uq_occurrence_user_timing"),
    )

    id = Column(Integer, primary_key=True, index=True)
    occurrence_id = Column(Integer, ForeignKey("task_occurrences.id"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    reminder_type = Column(SAEnum(NotificationType), nullable=False)
    timing = Column(SAEnum(ReminderTiming), nullable=True)
    scheduled_for = Column(DateTime(timezone=True), nullable=False, index=True)
    status = Column(SAEnum(NotificationStatus), default=NotificationStatus.PENDING)
    sent_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class NotificationHistory(Base):
    """Record of all notification delivery attempts."""
    __tablename__ = "notification_history"

    id = Column(Integer, primary_key=True, index=True)
    scheduled_reminder_id = Column(Integer, ForeignKey("scheduled_reminders.id"), nullable=True)
    occurrence_id = Column(Integer, ForeignKey("task_occurrences.id"), nullable=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    notification_type = Column(SAEnum(NotificationType), nullable=False)
    dedupe_key = Column(String(255), unique=True, nullable=False)  # Prevents duplicates
    status = Column(SAEnum(NotificationStatus), default=NotificationStatus.PENDING)
    scheduled_for = Column(DateTime(timezone=True), nullable=False)
    sent_at = Column(DateTime(timezone=True), nullable=True)
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
