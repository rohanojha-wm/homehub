from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.core.database import get_db
from app.models.models import Task, FamilyMember, OccurrenceStatus
from app.schemas.schemas import TaskCreate, TaskUpdate, TaskResponse
from app.api.auth import get_current_user
from app.services.recurrence import generate_occurrences_for_task

router = APIRouter(prefix="/api/tasks", tags=["tasks"])


@router.get("", response_model=list[TaskResponse])
def list_tasks(db: Session = Depends(get_db), _=Depends(get_current_user)):
    tasks = db.query(Task).filter(Task.is_active == True).all()
    results = []
    for task in tasks:
        member_name = None
        if task.assigned_member_id:
            member = db.query(FamilyMember).filter(FamilyMember.id == task.assigned_member_id).first()
            member_name = member.display_name if member else None
        results.append(TaskResponse(
            id=task.id,
            title=task.title,
            description=task.description,
            assignment_type=task.assignment_type.value if hasattr(task.assignment_type, 'value') else task.assignment_type,
            assigned_member_id=task.assigned_member_id,
            assigned_member_name=member_name,
            recurrence_type=task.recurrence_type.value if hasattr(task.recurrence_type, 'value') else task.recurrence_type,
            recurrence_config=task.recurrence_config,
            due_time=task.due_time,
            is_active=task.is_active,
            created_at=task.created_at,
            updated_at=task.updated_at,
        ))
    return results


@router.post("", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
def create_task(data: TaskCreate, db: Session = Depends(get_db), _=Depends(get_current_user)):
    task = Task(
        title=data.title,
        description=data.description,
        assignment_type=data.assignment_type.value,
        assigned_member_id=data.assigned_member_id if data.assignment_type.value == "individual" else None,
        recurrence_type=data.recurrence_type.value,
        recurrence_config=data.recurrence_config,
        due_time=data.due_time,
        is_active=True,
    )
    db.add(task)
    db.commit()
    db.refresh(task)

    # Generate initial occurrences
    generate_occurrences_for_task(db, task)

    member_name = None
    if task.assigned_member_id:
        member = db.query(FamilyMember).filter(FamilyMember.id == task.assigned_member_id).first()
        member_name = member.display_name if member else None

    return TaskResponse(
        id=task.id,
        title=task.title,
        description=task.description,
        assignment_type=task.assignment_type.value,
        assigned_member_id=task.assigned_member_id,
        assigned_member_name=member_name,
        recurrence_type=task.recurrence_type.value,
        recurrence_config=task.recurrence_config,
        due_time=task.due_time,
        is_active=task.is_active,
        created_at=task.created_at,
        updated_at=task.updated_at,
    )


@router.get("/{task_id}", response_model=TaskResponse)
def get_task(task_id: int, db: Session = Depends(get_db), _=Depends(get_current_user)):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    member_name = None
    if task.assigned_member_id:
        member = db.query(FamilyMember).filter(FamilyMember.id == task.assigned_member_id).first()
        member_name = member.display_name if member else None
    return TaskResponse(
        id=task.id,
        title=task.title,
        description=task.description,
        assignment_type=task.assignment_type.value,
        assigned_member_id=task.assigned_member_id,
        assigned_member_name=member_name,
        recurrence_type=task.recurrence_type.value,
        recurrence_config=task.recurrence_config,
        due_time=task.due_time,
        is_active=task.is_active,
        created_at=task.created_at,
        updated_at=task.updated_at,
    )


@router.put("/{task_id}", response_model=TaskResponse)
def update_task(task_id: int, data: TaskUpdate, db: Session = Depends(get_db), _=Depends(get_current_user)):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")

    if data.title is not None:
        task.title = data.title
    if data.description is not None:
        task.description = data.description
    if data.assignment_type is not None:
        task.assignment_type = data.assignment_type.value
    if data.assigned_member_id is not None:
        task.assigned_member_id = data.assigned_member_id
    if data.recurrence_type is not None:
        task.recurrence_type = data.recurrence_type.value
    if data.recurrence_config is not None:
        task.recurrence_config = data.recurrence_config
    if data.due_time is not None:
        task.due_time = data.due_time
    if data.is_active is not None:
        task.is_active = data.is_active

    db.commit()
    db.refresh(task)

    # Regenerate occurrences if recurrence changed
    if data.recurrence_type or data.recurrence_config:
        generate_occurrences_for_task(db, task)

    member_name = None
    if task.assigned_member_id:
        member = db.query(FamilyMember).filter(FamilyMember.id == task.assigned_member_id).first()
        member_name = member.display_name if member else None

    return TaskResponse(
        id=task.id,
        title=task.title,
        description=task.description,
        assignment_type=task.assignment_type.value,
        assigned_member_id=task.assigned_member_id,
        assigned_member_name=member_name,
        recurrence_type=task.recurrence_type.value,
        recurrence_config=task.recurrence_config,
        due_time=task.due_time,
        is_active=task.is_active,
        created_at=task.created_at,
        updated_at=task.updated_at,
    )


@router.delete("/{task_id}")
def delete_task(task_id: int, db: Session = Depends(get_db), _=Depends(get_current_user)):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    task.is_active = False
    db.commit()
    return {"message": "Task deactivated"}
