from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.core.database import get_db
from app.models.models import TaskOccurrence, OccurrenceStatus
from app.schemas.schemas import DashboardResponse, OccurrenceResponse
from app.api.auth import get_current_user
from app.api.occurrences import _build_occurrence_response
from app.services.recurrence import (
    generate_all_missing_occurrences,
    get_today_occurrences,
    get_weekly_occurrences,
    get_monthly_occurrences,
    get_annual_occurrences,
    get_upcoming_occurrences,
    get_today_str,
)

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])


@router.get("", response_model=DashboardResponse)
def get_dashboard(db: Session = Depends(get_db), _=Depends(get_current_user)):
    generate_all_missing_occurrences(db)

    today = get_today_occurrences(db)
    weekly = get_weekly_occurrences(db)
    monthly = get_monthly_occurrences(db)
    annual = get_annual_occurrences(db)
    upcoming = get_upcoming_occurrences(db)

    # Stats
    today_total = len(today)
    today_completed = sum(1 for o in today if o.status == OccurrenceStatus.COMPLETED)
    week_total = len(weekly)
    week_completed = sum(1 for o in weekly if o.status == OccurrenceStatus.COMPLETED)

    stats = {
        "today_total": today_total,
        "today_completed": today_completed,
        "today_pending": today_total - today_completed,
        "week_total": week_total,
        "week_completed": week_completed,
        "today_date": get_today_str(),
    }

    return DashboardResponse(
        today=[_build_occurrence_response(o, db) for o in today],
        weekly=[_build_occurrence_response(o, db) for o in weekly],
        monthly=[_build_occurrence_response(o, db) for o in monthly],
        annual=[_build_occurrence_response(o, db) for o in annual],
        upcoming=[_build_occurrence_response(o, db) for o in upcoming],
        stats=stats,
    )
