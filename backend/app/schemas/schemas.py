from pydantic import BaseModel, field_validator
from typing import Optional, List
from datetime import datetime
from enum import Enum


# --- Enums for API ---
class UserRoleEnum(str, Enum):
    admin = "admin"
    member = "member"


class AssignmentTypeEnum(str, Enum):
    individual = "individual"
    shared = "shared"


class RecurrenceTypeEnum(str, Enum):
    daily = "daily"
    weekly = "weekly"
    monthly = "monthly"
    annual = "annual"


class OccurrenceStatusEnum(str, Enum):
    pending = "pending"
    completed = "completed"


# --- Auth ---
class LoginRequest(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserResponse(BaseModel):
    id: int
    family_member_id: int
    username: str
    role: str
    is_active: bool
    family_member_name: Optional[str] = None

    class Config:
        from_attributes = True


# --- Family Member ---
class FamilyMemberCreate(BaseModel):
    display_name: str
    avatar_color: Optional[str] = "#6366f1"


class FamilyMemberUpdate(BaseModel):
    display_name: Optional[str] = None
    avatar_color: Optional[str] = None
    is_active: Optional[bool] = None


class FamilyMemberResponse(BaseModel):
    id: int
    display_name: str
    avatar_color: str
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


# --- Task ---
class TaskCreate(BaseModel):
    title: str
    description: Optional[str] = None
    assignment_type: AssignmentTypeEnum = AssignmentTypeEnum.individual
    assigned_member_id: Optional[int] = None
    recurrence_type: RecurrenceTypeEnum
    recurrence_config: str  # JSON string
    due_time: Optional[str] = None  # "HH:MM"

    @field_validator("recurrence_config")
    @classmethod
    def validate_recurrence_config(cls, v: str) -> str:
        import json
        try:
            json.loads(v)
        except json.JSONDecodeError:
            raise ValueError("recurrence_config must be valid JSON")
        return v


class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    assignment_type: Optional[AssignmentTypeEnum] = None
    assigned_member_id: Optional[int] = None
    recurrence_type: Optional[RecurrenceTypeEnum] = None
    recurrence_config: Optional[str] = None
    due_time: Optional[str] = None
    is_active: Optional[bool] = None


class TaskResponse(BaseModel):
    id: int
    title: str
    description: Optional[str]
    assignment_type: str
    assigned_member_id: Optional[int]
    assigned_member_name: Optional[str] = None
    recurrence_type: str
    recurrence_config: str
    due_time: Optional[str]
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# --- Occurrence ---
class OccurrenceResponse(BaseModel):
    id: int
    task_id: int
    task_title: Optional[str] = None
    scheduled_date: str
    due_at: Optional[datetime]
    status: str
    completed_by_user_id: Optional[int]
    completed_by_name: Optional[str] = None
    completed_at: Optional[datetime]
    assigned_member_id: Optional[int] = None
    assigned_member_name: Optional[str] = None
    assignment_type: Optional[str] = None
    avatar_color: Optional[str] = None

    class Config:
        from_attributes = True


# --- Completion ---
class CompleteRequest(BaseModel):
    user_id: int


class CompletionHistoryResponse(BaseModel):
    id: int
    task_occurrence_id: int
    task_title: Optional[str] = None
    action: str
    actor_user_id: int
    actor_name: Optional[str] = None
    timestamp: datetime

    class Config:
        from_attributes = True


# --- Dashboard ---
class DashboardResponse(BaseModel):
    today: List[OccurrenceResponse]
    weekly: List[OccurrenceResponse]
    monthly: List[OccurrenceResponse]
    annual: List[OccurrenceResponse]
    upcoming: List[OccurrenceResponse]
    stats: dict
