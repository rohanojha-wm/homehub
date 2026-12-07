import json
from datetime import datetime, date, timedelta
from typing import List, Optional

from sqlalchemy.orm import Session

from app.models.models import Task, TaskOccurrence, OccurrenceStatus
from app.core.config import settings

import pytz


def get_household_tz():
    return pytz.timezone(settings.HOUSEHOLD_TIMEZONE)


def get_today_str() -> str:
    tz = get_household_tz()
    return datetime.now(tz).strftime("%Y-%m-%d")


def get_today_date() -> date:
    tz = get_household_tz()
    return datetime.now(tz).date()


def generate_occurrences_for_task(db: Session, task: Task, from_date: Optional[date] = None) -> List[TaskOccurrence]:
    """Generate missing occurrences for a task. Idempotent — uses unique constraint."""
    if not task.is_active:
        return []

    if from_date is None:
        from_date = get_today_date() - timedelta(days=30)

    config = json.loads(task.recurrence_config)
    occurrences = []

    if task.recurrence_type.value == "daily":
        occurrences = _generate_daily(config, from_date)
    elif task.recurrence_type.value == "weekly":
        occurrences = _generate_weekly(config, from_date)
    elif task.recurrence_type.value == "monthly":
        occurrences = _generate_monthly(config, from_date)
    elif task.recurrence_type.value == "annual":
        occurrences = _generate_annual(config, from_date)

    created = []
    tz = get_household_tz()

    for sched_date in occurrences:
        # Check if occurrence already exists (idempotent)
        existing = db.query(TaskOccurrence).filter(
            TaskOccurrence.task_id == task.id,
            TaskOccurrence.scheduled_date == sched_date.strftime("%Y-%m-%d"),
        ).first()

        if existing:
            continue

        due_at = None
        if task.due_time:
            hour, minute = task.due_time.split(":")
            due_at = datetime(
                sched_date.year, sched_date.month, sched_date.day,
                int(hour), int(minute), tzinfo=tz
            )

        occurrence = TaskOccurrence(
            task_id=task.id,
            scheduled_date=sched_date.strftime("%Y-%m-%d"),
            due_at=due_at,
            status=OccurrenceStatus.PENDING,
        )
        db.add(occurrence)
        created.append(occurrence)

    if created:
        db.commit()
        for o in created:
            db.refresh(o)

    return created


def _generate_daily(config: dict, from_date: date) -> List[date]:
    """Generate daily occurrences for the next 90 days."""
    dates = []
    current = from_date
    end = from_date + timedelta(days=90)
    while current <= end:
        dates.append(current)
        current += timedelta(days=1)
    return dates


def _generate_weekly(config: dict, from_date: date) -> List[date]:
    """Generate weekly occurrences based on configured weekdays.
    config: {"weekdays": [0, 1, 2, 3, 4]}  # 0=Monday, 6=Sunday
    """
    weekdays = config.get("weekdays", [0, 1, 2, 3, 4])
    dates = []
    current = from_date
    end = from_date + timedelta(days=90)

    while current <= end:
        if current.weekday() in weekdays:
            dates.append(current)
        current += timedelta(days=1)

    return dates


def _generate_monthly(config: dict, from_date: date) -> List[date]:
    """Generate monthly occurrences.
    config: {"day": 15}  or  {"day": -1} for last day of month
    """
    day = config.get("day", 1)
    dates = []
    current = from_date.replace(day=1)
    end = from_date + timedelta(days=365)

    while current <= end:
        if day == -1:
            # Last day of month
            if current.month == 12:
                last_day = current.replace(day=31)
            else:
                last_day = current.replace(month=current.month + 1, day=1) - timedelta(days=1)
            dates.append(last_day.date())
        else:
            try:
                target = current.replace(day=day)
                dates.append(target.date())
            except ValueError:
                # Day doesn't exist in this month (e.g., Feb 30), skip
                pass
        # Move to next month
        if current.month == 12:
            current = current.replace(year=current.year + 1, month=1)
        else:
            current = current.replace(month=current.month + 1)

    return dates


def _generate_annual(config: dict, from_date: date) -> List[date]:
    """Generate annual occurrences.
    config: {"month": 3, "day": 15}
    """
    month = config.get("month", 1)
    day = config.get("day", 1)
    dates = []
    year = from_date.year

    for y in [year, year + 1]:
        try:
            target = date(y, month, day)
            if target >= from_date:
                dates.append(target)
        except ValueError:
            pass

    return dates


def generate_all_missing_occurrences(db: Session) -> int:
    """Generate missing occurrences for all active tasks. Returns count of new occurrences."""
    tasks = db.query(Task).filter(Task.is_active == True).all()
    total = 0
    for task in tasks:
        created = generate_occurrences_for_task(db, task)
        total += len(created)
    return total


def get_today_occurrences(db: Session) -> List[TaskOccurrence]:
    today_str = get_today_str()
    return db.query(TaskOccurrence).filter(
        TaskOccurrence.scheduled_date == today_str
    ).all()


def get_weekly_occurrences(db: Session) -> List[TaskOccurrence]:
    today = get_today_date()
    week_start = today - timedelta(days=today.weekday())
    week_end = week_start + timedelta(days=6)
    return db.query(TaskOccurrence).filter(
        TaskOccurrence.scheduled_date >= week_start.strftime("%Y-%m-%d"),
        TaskOccurrence.scheduled_date <= week_end.strftime("%Y-%m-%d"),
    ).all()


def get_monthly_occurrences(db: Session) -> List[TaskOccurrence]:
    today = get_today_date()
    month_start = today.replace(day=1)
    if today.month == 12:
        month_end = today.replace(year=today.year + 1, month=1, day=1) - timedelta(days=1)
    else:
        month_end = today.replace(month=today.month + 1, day=1) - timedelta(days=1)
    return db.query(TaskOccurrence).filter(
        TaskOccurrence.scheduled_date >= month_start.strftime("%Y-%m-%d"),
        TaskOccurrence.scheduled_date <= month_end.strftime("%Y-%m-%d"),
    ).all()


def get_annual_occurrences(db: Session) -> List[TaskOccurrence]:
    today = get_today_date()
    year_start = today.replace(month=1, day=1)
    year_end = today.replace(month=12, day=31)
    return db.query(TaskOccurrence).filter(
        TaskOccurrence.scheduled_date >= year_start.strftime("%Y-%m-%d"),
        TaskOccurrence.scheduled_date <= year_end.strftime("%Y-%m-%d"),
    ).all()


def get_upcoming_occurrences(db: Session, days_ahead: int = 14) -> List[TaskOccurrence]:
    today = get_today_date()
    end = today + timedelta(days=days_ahead)
    return db.query(TaskOccurrence).filter(
        TaskOccurrence.scheduled_date > today.strftime("%Y-%m-%d"),
        TaskOccurrence.scheduled_date <= end.strftime("%Y-%m-%d"),
        TaskOccurrence.status == OccurrenceStatus.PENDING,
    ).order_by(TaskOccurrence.scheduled_date).all()
