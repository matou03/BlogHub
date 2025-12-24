from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models import Tag
from app.schemas import TagCreate, TagResponse
from app.auth import get_current_user_required

router = APIRouter(prefix="/api/tags", tags=["tags"])


@router.get("", response_model=List[TagResponse])
async def get_all_tags(db: Session = Depends(get_db)):
    """Get all available tags"""
    tags = db.query(Tag).order_by(Tag.name).all()
    return tags


@router.post("", response_model=TagResponse)
async def create_tag(
    tag_data: TagCreate,
    current_user = Depends(get_current_user_required),
    db: Session = Depends(get_db)
):
    """Create a new tag"""
    existing = db.query(Tag).filter(Tag.name == tag_data.name).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="标签已存在"
        )
    
    tag = Tag(name=tag_data.name, color=tag_data.color)
    db.add(tag)
    db.commit()
    db.refresh(tag)
    return tag


@router.get("/{tag_id}", response_model=TagResponse)
async def get_tag(tag_id: int, db: Session = Depends(get_db)):
    """Get a specific tag"""
    tag = db.query(Tag).filter(Tag.id == tag_id).first()
    if not tag:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="标签不存在"
        )
    return tag


@router.delete("/{tag_id}")
async def delete_tag(
    tag_id: int,
    current_user = Depends(get_current_user_required),
    db: Session = Depends(get_db)
):
    """Delete a tag"""
    tag = db.query(Tag).filter(Tag.id == tag_id).first()
    if not tag:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="标签不存在"
        )
    
    db.delete(tag)
    db.commit()
    return {"message": "标签已删除"}
