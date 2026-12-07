from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, timezone

from app.core.database import get_db
from app.models.models import TaskOccurrence, Task, User, FamilyMember, OccurrenceStatus, TaskCompletionHistory, CompletionAction
from app.schemas.schemas import OccurrenceResponse, CompleteRequest, CompletionHistoryResponse
from app.api.auth import get_current_user
from app.services.recurrence import generate_all_missing_occurrences

router = APIRouter(prefix="/api/occurrences", tags=["occurrences"])


def _build_occurrence_response(occ: TaskOccurrence, db: Session) -> OccurrenceResponse:
    task = db.query(Task).filter(Task.id == occ.task_id).first()
    task_title = task.title if task else None
    assigned_member_id = task.assigned_member_id if task else None
    assignment_type = task.assignment_type.value if task and hasattr(task.assignment_type, 'value') else None

    assigned_member_name = None
    avatar_color = None
    if assigned_member_id:
        member = db.query(FamilyMember).filter(FamilyMember.id == assigned_member_id).first()
        if member:
            assigned_member_name = member.display_name
            avatar_color = member.avatar_color

    completed_by_name = None
    if occ.completed_by_user_id:
        user = db.query(User).filter(User.id == occ.completed_by_user_id).first()
        if user:
            member = db.query(FamilyMember).filter(FamilyMember.id == user.family_member_id).first()
            completed_by_name = member.display_name if member else user.username

    return OccurrenceResponse(
        id=occ.id,
        task_id=occ.task_id,
        task_title=task_title,
        scheduled_date=occ.scheduled_date,
        due_at=occ.due_at,
        status=occ.status.value if hasattr(occ.status, 'value') else occ.status,
        completed_by_user_id=occ.completed_by_user_id,
        completed_by_name=completed_by_name,
        completed_at=occ.completed_at,
        assigned_member_id=assigned_member_id,
        assigned_member_name=assigned_member_name,
        assignment_type=assignment_type,
        avatar_color=avatar_color,
    )


@router.get("", response_model=list[OccurrenceResponse])
def list_occurrences(
    status_filter: Optional[str] = None,
    date_from: Optional[str] = None,
    date_to: Optional[str] = None,
    db: Session = Depends(get_db),
    _=Depends(get_current_user),
):
    # Generate missing occurrences first
    generate_all_missing_occurrences(db)

    query = db.query(TaskOccurrence)
    if status_filter:
        query = query.filter(TaskOccurrence.status == status_filter)
    if date_from:
        query = query.filter(TaskOccurrence.scheduled_date >= date_from)
    if date_to:
        query = query.filter(TaskOccurrence.scheduled_date <= date_to)

    occurrences = query.order_by(TaskOccurrence.scheduled_date).all()
    return [_build_occurrence_response(occ, db) for occ in occurrences]


@router.get("/today", response_model=list[OccurrenceResponse])
def get_today_occurrences(db: Session = Depends(get_db), _=Depends(get_current_user)):
    generate_all_missing_occurrences(db)

    from app.services.recurrence import get_today_occurrences as get_today
    occurrences = get_today(db)
    return [_build_occurrence_response(occ, db) for occ in occurrences]


@router.get("/history", response_model=list[CompletionHistoryResponse])
def get_history(db: Session = Depends(get_db), _=Depends(get_current_user)):
    history = db.query(TaskCompletionHistory).order_by(TaskCompletionHistory.timestamp.desc()).limit(100).all()
    results = []
    for h in history:
        occ = db.query(TaskOccurrence).filter(TaskOccurrence.id == h.task_occurrence_id).first()
        task = db.query(Task).filter(Task.id == occ.task_id).first() if occ else None
        actor = db.query(User).filter(User.id == h.actor_user_id).first()
        actor_name = None
        if actor:
            member = db.query(FamilyMember).filter(FamilyMember.id == actor.family_member_id).first()
            actor_name = member.display_name if member else actor.username

        results.append(CompletionHistoryResponse(
            id=h.id,
            task_occurrence_id=h.task_occurrence_id,
            task_title=task.title if task else None,
            action=h.action.value if hasattr(h.action, 'value') else h.action,
            actor_user_id=h.actor_user_id,
            actor_name=actor_name,
            timestamp=h.timestamp,
        ))
    return results


@router.post("/{occurrence_id}/complete", response_model=OccurrenceResponse)
def complete_occurrence(occurrence_id: int, data: CompleteRequest, db: Session = Depends(get_db), _=Depends(get_current_user)):
    occ = db.query(TaskOccurrence).filter(TaskOccurrence.id == occurrence_id).first()
    if not occ:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Occurrence not found")
    if occ.status == OccurrenceStatus.COMPLETED:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Occurrence already completed")

    occ.status = OccurrenceStatus.COMPLETED
    occ.completed_by_user_id = data.user_id
    occ.completed_at = datetime.now(timezone.utc)

    # Record history
    history = TaskCompletionHistory(
        task_occurrence_id=occ.id,
        action=CompletionAction.COMPLETED,
        actor_user_id=data.user_id,
    )
    db.add(history)
    db.commit()
    db.refresh(occ)

    return _build_occurrence_response(occ, db)


@router.post("/{occurrence_id}/undo", response_model=OccurrenceResponse)
def undo_occurrence(occurrence_id: int, data: CompleteRequest, db: Session = Depends(get_db), _=Depends(get_current_user)):
    occ = db.query(TaskOccurrence).filter(TaskOccurrence.id == occurrence_id).first()
    if not occ:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Occurrence not found")
    if occ.status != OccurrenceStatus.COMPLETED:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Occurrence is not completed")

    occ.status = OccurrenceStatus.PENDING
    occ.completed_by_user_id = None
    occ.completed_at = None

    # Record history
    history = TaskCompletionHistory(
        task_occurrence_id=occ.id,
        action=CompletionAction.UNDONE,
        actor_user_id=data.user_id,
    )
    db.add(history)
    db.commit()
    db.refresh(occ)

    return _build_occurrence_response(occ, db)
