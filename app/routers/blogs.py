from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func, desc
from typing import Optional, List
from app.database import get_db
from app.models import User, Blog, Comment, Like, Tag
from app.schemas import BlogCreate, BlogUpdate, BlogResponse, BlogListResponse
from app.auth import get_current_user, get_current_user_required

router = APIRouter(prefix="/api/blogs", tags=["blogs"])


def get_blog_with_counts(db: Session, blog: Blog, current_user: Optional[User] = None):
    like_count = db.query(func.count(Like.id)).filter(Like.blog_id == blog.id).scalar()
    comment_count = db.query(func.count(Comment.id)).filter(Comment.blog_id == blog.id).scalar()
    is_liked = False
    if current_user:
        is_liked = db.query(Like).filter(
            Like.blog_id == blog.id,
            Like.user_id == current_user.id
        ).first() is not None
    
    return {
        **blog.__dict__,
        "author": blog.author,
        "like_count": like_count,
        "comment_count": comment_count,
        "is_liked": is_liked,
        "tags": blog.tags
    }


@router.post("", response_model=BlogResponse)
async def create_blog(
    blog_data: BlogCreate,
    current_user: User = Depends(get_current_user_required),
    db: Session = Depends(get_db)
):
    summary = blog_data.summary
    if not summary and blog_data.content:
        summary = blog_data.content[:200] + "..." if len(blog_data.content) > 200 else blog_data.content
    
    db_blog = Blog(
        title=blog_data.title,
        content=blog_data.content,
        summary=summary,
        cover_image=blog_data.cover_image or "",
        is_published=blog_data.is_published,
        author_id=current_user.id
    )
    
    # Add tags if provided
    if blog_data.tag_ids:
        tags = db.query(Tag).filter(Tag.id.in_(blog_data.tag_ids)).all()
        db_blog.tags = tags
    
    db.add(db_blog)
    db.commit()
    db.refresh(db_blog)
    
    return get_blog_with_counts(db, db_blog, current_user)


@router.get("", response_model=List[BlogListResponse])
async def get_blogs(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=50),
    search: Optional[str] = None,
    author_id: Optional[int] = None,
    tag_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user)
):
    query = db.query(Blog).options(joinedload(Blog.author), joinedload(Blog.tags)).filter(Blog.is_published == True)
    
    if search:
        query = query.filter(Blog.title.contains(search) | Blog.content.contains(search))
    
    if author_id:
        query = query.filter(Blog.author_id == author_id)
    
    if tag_id:
        query = query.filter(Blog.tags.any(Tag.id == tag_id))
    
    query = query.order_by(desc(Blog.created_at))
    
    offset = (page - 1) * page_size
    blogs = query.offset(offset).limit(page_size).all()
    
    result = []
    for blog in blogs:
        like_count = db.query(func.count(Like.id)).filter(Like.blog_id == blog.id).scalar()
        comment_count = db.query(func.count(Comment.id)).filter(Comment.blog_id == blog.id).scalar()
        result.append({
            **blog.__dict__,
            "author": blog.author,
            "like_count": like_count,
            "comment_count": comment_count,
            "tags": blog.tags
        })
    
    return result


@router.get("/my", response_model=List[BlogListResponse])
async def get_my_blogs(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=50),
    current_user: User = Depends(get_current_user_required),
    db: Session = Depends(get_db)
):
    query = db.query(Blog).options(joinedload(Blog.author), joinedload(Blog.tags)).filter(Blog.author_id == current_user.id)
    query = query.order_by(desc(Blog.created_at))
    
    offset = (page - 1) * page_size
    blogs = query.offset(offset).limit(page_size).all()
    
    result = []
    for blog in blogs:
        like_count = db.query(func.count(Like.id)).filter(Like.blog_id == blog.id).scalar()
        comment_count = db.query(func.count(Comment.id)).filter(Comment.blog_id == blog.id).scalar()
        result.append({
            **blog.__dict__,
            "author": blog.author,
            "like_count": like_count,
            "comment_count": comment_count,
            "tags": blog.tags
        })
    
    return result


@router.get("/{blog_id}", response_model=BlogResponse)
async def get_blog(
    blog_id: int,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user)
):
    blog = db.query(Blog).filter(Blog.id == blog_id).first()
    if not blog:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Blog not found"
        )
    
    blog.view_count += 1
    db.commit()
    
    # Reload with relationships
    blog = db.query(Blog).options(joinedload(Blog.author), joinedload(Blog.tags)).filter(Blog.id == blog_id).first()
    
    return get_blog_with_counts(db, blog, current_user)


@router.put("/{blog_id}", response_model=BlogResponse)
async def update_blog(
    blog_id: int,
    blog_data: BlogUpdate,
    current_user: User = Depends(get_current_user_required),
    db: Session = Depends(get_db)
):
    blog = db.query(Blog).filter(Blog.id == blog_id).first()
    if not blog:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Blog not found"
        )
    
    if blog.author_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to update this blog"
        )
    
    if blog_data.title is not None:
        blog.title = blog_data.title
    if blog_data.content is not None:
        blog.content = blog_data.content
    if blog_data.summary is not None:
        blog.summary = blog_data.summary
    if blog_data.cover_image is not None:
        blog.cover_image = blog_data.cover_image
    if blog_data.is_published is not None:
        blog.is_published = blog_data.is_published
    if blog_data.tag_ids is not None:
        tags = db.query(Tag).filter(Tag.id.in_(blog_data.tag_ids)).all()
        blog.tags = tags
    
    db.commit()
    db.refresh(blog)
    
    return get_blog_with_counts(db, blog, current_user)


@router.delete("/{blog_id}")
async def delete_blog(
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
    
    if blog.author_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to delete this blog"
        )
    
    db.delete(blog)
    db.commit()
    
    return {"message": "Blog deleted successfully"}
