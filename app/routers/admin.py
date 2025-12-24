from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func, desc
from typing import List, Optional
from app.database import get_db
from app.models import User, Blog, Comment, Like, Tag
from app.auth import get_admin_user
from pydantic import BaseModel

router = APIRouter(prefix="/api/admin", tags=["admin"])


class AdminStats(BaseModel):
    total_users: int
    total_blogs: int
    total_comments: int
    total_likes: int
    total_tags: int


class AdminUserResponse(BaseModel):
    id: int
    username: str
    email: str
    avatar: str
    bio: str
    is_active: bool
    is_admin: bool
    created_at: str
    blog_count: int
    comment_count: int

    class Config:
        from_attributes = True


class AdminBlogResponse(BaseModel):
    id: int
    title: str
    author_id: int
    author_username: str
    is_published: bool
    view_count: int
    like_count: int
    comment_count: int
    created_at: str

    class Config:
        from_attributes = True


class AdminCommentResponse(BaseModel):
    id: int
    content: str
    blog_id: int
    blog_title: str
    author_id: int
    author_username: str
    created_at: str

    class Config:
        from_attributes = True


@router.get("/stats", response_model=AdminStats)
async def get_admin_stats(
        admin: User = Depends(get_admin_user),
        db: Session = Depends(get_db)
):
    return {
        "total_users": db.query(func.count(User.id)).scalar(),
        "total_blogs": db.query(func.count(Blog.id)).scalar(),
        "total_comments": db.query(func.count(Comment.id)).scalar(),
        "total_likes": db.query(func.count(Like.id)).scalar(),
        "total_tags": db.query(func.count(Tag.id)).scalar()
    }


@router.get("/users", response_model=List[AdminUserResponse])
async def get_all_users(
        page: int = Query(1, ge=1),
        page_size: int = Query(20, ge=1, le=100),
        search: Optional[str] = None,
        admin: User = Depends(get_admin_user),
        db: Session = Depends(get_db)
):
    query = db.query(User)

    if search:
        query = query.filter(
            (User.username.ilike(f"%{search}%")) |
            (User.email.ilike(f"%{search}%"))
        )

    users = query.order_by(desc(User.created_at)).offset((page - 1) * page_size).limit(page_size).all()

    result = []
    for user in users:
        blog_count = db.query(func.count(Blog.id)).filter(Blog.author_id == user.id).scalar()
        comment_count = db.query(func.count(Comment.id)).filter(Comment.author_id == user.id).scalar()
        result.append({
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "avatar": user.avatar,
            "bio": user.bio or "",
            "is_active": user.is_active,
            "is_admin": user.is_admin,
            "created_at": user.created_at.isoformat() if user.created_at else "",
            "blog_count": blog_count,
            "comment_count": comment_count
        })

    return result


@router.put("/users/{user_id}/toggle-admin")
async def toggle_user_admin(
        user_id: int,
        admin: User = Depends(get_admin_user),
        db: Session = Depends(get_db)
):
    if user_id == admin.id:
        raise HTTPException(status_code=400, detail="Cannot modify your own admin status")

    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    user.is_admin = not user.is_admin
    db.commit()

    return {"message": f"User admin status updated", "is_admin": user.is_admin}


@router.put("/users/{user_id}/toggle-active")
async def toggle_user_active(
        user_id: int,
        admin: User = Depends(get_admin_user),
        db: Session = Depends(get_db)
):
    if user_id == admin.id:
        raise HTTPException(status_code=400, detail="Cannot deactivate yourself")

    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    user.is_active = not user.is_active
    db.commit()

    return {"message": f"User status updated", "is_active": user.is_active}


@router.delete("/users/{user_id}")
async def delete_user(
        user_id: int,
        admin: User = Depends(get_admin_user),
        db: Session = Depends(get_db)
):
    if user_id == admin.id:
        raise HTTPException(status_code=400, detail="Cannot delete yourself")

    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    db.delete(user)
    db.commit()

    return {"message": "User deleted successfully"}


@router.get("/blogs", response_model=List[AdminBlogResponse])
async def get_all_blogs(
        page: int = Query(1, ge=1),
        page_size: int = Query(20, ge=1, le=100),
        search: Optional[str] = None,
        admin: User = Depends(get_admin_user),
        db: Session = Depends(get_db)
):
    query = db.query(Blog).options(joinedload(Blog.author))

    if search:
        query = query.filter(Blog.title.ilike(f"%{search}%"))

    blogs = query.order_by(desc(Blog.created_at)).offset((page - 1) * page_size).limit(page_size).all()

    result = []
    for blog in blogs:
        like_count = db.query(func.count(Like.id)).filter(Like.blog_id == blog.id).scalar()
        comment_count = db.query(func.count(Comment.id)).filter(Comment.blog_id == blog.id).scalar()
        result.append({
            "id": blog.id,
            "title": blog.title,
            "author_id": blog.author_id,
            "author_username": blog.author.username if blog.author else "Unknown",
            "is_published": blog.is_published,
            "view_count": blog.view_count,
            "like_count": like_count,
            "comment_count": comment_count,
            "created_at": blog.created_at.isoformat() if blog.created_at else ""
        })

    return result


@router.put("/blogs/{blog_id}/toggle-publish")
async def toggle_blog_publish(
        blog_id: int,
        admin: User = Depends(get_admin_user),
        db: Session = Depends(get_db)
):
    blog = db.query(Blog).filter(Blog.id == blog_id).first()
    if not blog:
        raise HTTPException(status_code=404, detail="Blog not found")

    blog.is_published = not blog.is_published
    db.commit()

    return {"message": "Blog status updated", "is_published": blog.is_published}


@router.delete("/blogs/{blog_id}")
async def delete_blog(
        blog_id: int,
        admin: User = Depends(get_admin_user),
        db: Session = Depends(get_db)
):
    blog = db.query(Blog).filter(Blog.id == blog_id).first()
    if not blog:
        raise HTTPException(status_code=404, detail="Blog not found")

    db.delete(blog)
    db.commit()

    return {"message": "Blog deleted successfully"}


@router.get("/comments", response_model=List[AdminCommentResponse])
async def get_all_comments(
        page: int = Query(1, ge=1),
        page_size: int = Query(20, ge=1, le=100),
        search: Optional[str] = None,
        admin: User = Depends(get_admin_user),
        db: Session = Depends(get_db)
):
    query = db.query(Comment).options(
        joinedload(Comment.author),
        joinedload(Comment.blog)
    )

    if search:
        query = query.filter(Comment.content.ilike(f"%{search}%"))

    comments = query.order_by(desc(Comment.created_at)).offset((page - 1) * page_size).limit(page_size).all()

    result = []
    for comment in comments:
        result.append({
            "id": comment.id,
            "content": comment.content[:100] + "..." if len(comment.content) > 100 else comment.content,
            "blog_id": comment.blog_id,
            "blog_title": comment.blog.title if comment.blog else "Deleted",
            "author_id": comment.author_id,
            "author_username": comment.author.username if comment.author else "Unknown",
            "created_at": comment.created_at.isoformat() if comment.created_at else ""
        })

    return result


def delete_comment_recursive(db: Session, comment_id: int):
    """递归删除评论及其所有子评论"""
    children = db.query(Comment).filter(Comment.parent_id == comment_id).all()
    for child in children:
        delete_comment_recursive(db, child.id)

    comment = db.query(Comment).filter(Comment.id == comment_id).first()
    if comment:
        db.delete(comment)


@router.delete("/comments/{comment_id}")
async def delete_comment(
        comment_id: int,
        admin: User = Depends(get_admin_user),
        db: Session = Depends(get_db)
):
    comment = db.query(Comment).filter(Comment.id == comment_id).first()
    if not comment:
        raise HTTPException(status_code=404, detail="Comment not found")

    delete_comment_recursive(db, comment_id)
    db.commit()

    return {"message": "Comment deleted successfully"}
