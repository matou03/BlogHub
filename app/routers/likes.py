from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func, desc
from typing import List
from app.database import get_db
from app.models import User, Blog, Like, Comment
from app.schemas import BlogListResponse
from app.auth import get_current_user_required

router = APIRouter(prefix="/api/likes", tags=["likes"])


@router.post("/blog/{blog_id}")
async def toggle_like(
    blog_id: int,
    current_user: User = Depends(get_current_user_required),
    db: Session = Depends(get_db)
):
    blog = db.query(Blog).filter(Blog.id == blog_id).first()
    if not blog:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Blog not found"
        )
    
    existing_like = db.query(Like).filter(
        Like.blog_id == blog_id,
        Like.user_id == current_user.id
    ).first()
    
    if existing_like:
        db.delete(existing_like)
        db.commit()
        is_liked = False
    else:
        new_like = Like(blog_id=blog_id, user_id=current_user.id)
        db.add(new_like)
        db.commit()
        is_liked = True
    
    like_count = db.query(func.count(Like.id)).filter(Like.blog_id == blog_id).scalar()
    
    return {
        "is_liked": is_liked,
        "like_count": like_count
    }


@router.get("/blog/{blog_id}")
async def get_like_status(
    blog_id: int,
    current_user: User = Depends(get_current_user_required),
    db: Session = Depends(get_db)
):
    blog = db.query(Blog).filter(Blog.id == blog_id).first()
    if not blog:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Blog not found"
        )
    
    is_liked = db.query(Like).filter(
        Like.blog_id == blog_id,
        Like.user_id == current_user.id
    ).first() is not None
    
    like_count = db.query(func.count(Like.id)).filter(Like.blog_id == blog_id).scalar()
    
    return {
        "is_liked": is_liked,
        "like_count": like_count
    }


@router.get("/my", response_model=List[BlogListResponse])
async def get_my_liked_blogs(
    current_user: User = Depends(get_current_user_required),
    db: Session = Depends(get_db)
):
    """Get all blogs liked by the current user"""
    likes = db.query(Like).filter(
        Like.user_id == current_user.id
    ).order_by(desc(Like.created_at)).all()
    
    result = []
    for like in likes:
        blog = db.query(Blog).options(joinedload(Blog.author)).filter(
            Blog.id == like.blog_id,
            Blog.is_published == True
        ).first()
        
        if blog:
            like_count = db.query(func.count(Like.id)).filter(Like.blog_id == blog.id).scalar()
            comment_count = db.query(func.count(Comment.id)).filter(Comment.blog_id == blog.id).scalar()
            result.append({
                **blog.__dict__,
                "author": blog.author,
                "like_count": like_count,
                "comment_count": comment_count
            })
    
    return result
