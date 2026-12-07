from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.models import FamilyMember
from app.schemas.schemas import FamilyMemberCreate, FamilyMemberUpdate, FamilyMemberResponse
from app.api.auth import get_current_user

router = APIRouter(prefix="/api/family-members", tags=["family-members"])


@router.get("", response_model=list[FamilyMemberResponse])
def list_family_members(db: Session = Depends(get_db), _=Depends(get_current_user)):
    return db.query(FamilyMember).filter(FamilyMember.is_active == True).all()


@router.post("", response_model=FamilyMemberResponse, status_code=status.HTTP_201_CREATED)
def create_family_member(data: FamilyMemberCreate, db: Session = Depends(get_db), _=Depends(get_current_user)):
    member = FamilyMember(display_name=data.display_name, avatar_color=data.avatar_color)
    db.add(member)
    db.commit()
    db.refresh(member)
    return member


@router.put("/{member_id}", response_model=FamilyMemberResponse)
def update_family_member(member_id: int, data: FamilyMemberUpdate, db: Session = Depends(get_db), _=Depends(get_current_user)):
    member = db.query(FamilyMember).filter(FamilyMember.id == member_id).first()
    if not member:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Family member not found")
    if data.display_name is not None:
        member.display_name = data.display_name
    if data.avatar_color is not None:
        member.avatar_color = data.avatar_color
    if data.is_active is not None:
        member.is_active = data.is_active
    db.commit()
    db.refresh(member)
    return member


@router.delete("/{member_id}")
def delete_family_member(member_id: int, db: Session = Depends(get_db), _=Depends(get_current_user)):
    member = db.query(FamilyMember).filter(FamilyMember.id == member_id).first()
    if not member:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Family member not found")
    member.is_active = False
    db.commit()
    return {"message": "Family member deactivated"}
