from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import desc
from typing import List
from app.database import get_db
from app.models import User, Blog, Comment
from app.schemas import CommentCreate, CommentResponse
from app.auth import get_current_user_required

router = APIRouter(prefix="/api/comments", tags=["comments"])


def build_comment_tree(comments: List[Comment]) -> List[dict]:
    comment_map = {}
    root_comments = []

    for comment in comments:
        comment_dict = {
            "id": comment.id,
            "content": comment.content,
            "blog_id": comment.blog_id,
            "author": {
                "id": comment.author.id,
                "username": comment.author.username,
                "avatar": comment.author.avatar
            },
            "parent_id": comment.parent_id,
            "created_at": comment.created_at,
            "replies": []
        }
        comment_map[comment.id] = comment_dict

    for comment in comments:
        comment_dict = comment_map[comment.id]
        if comment.parent_id is None:
            root_comments.append(comment_dict)
        else:
            parent = comment_map.get(comment.parent_id)
            if parent:
                parent["replies"].append(comment_dict)

    return root_comments


@router.post("/blog/{blog_id}", response_model=CommentResponse)
async def create_comment(
        blog_id: int,
        comment_data: CommentCreate,
        current_user: User = Depends(get_current_user_required),
        db: Session = Depends(get_db)
):
    blog = db.query(Blog).filter(Blog.id == blog_id).first()
    if not blog:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Blog not found"
        )

    if comment_data.parent_id:
        parent_comment = db.query(Comment).filter(
            Comment.id == comment_data.parent_id,
            Comment.blog_id == blog_id
        ).first()
        if not parent_comment:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Parent comment not found"
            )

    db_comment = Comment(
        content=comment_data.content,
        blog_id=blog_id,
        author_id=current_user.id,
        parent_id=comment_data.parent_id
    )
    db.add(db_comment)
    db.commit()
    db.refresh(db_comment)

    return {
        "id": db_comment.id,
        "content": db_comment.content,
        "blog_id": db_comment.blog_id,
        "author": {
            "id": current_user.id,
            "username": current_user.username,
            "avatar": current_user.avatar
        },
        "parent_id": db_comment.parent_id,
        "created_at": db_comment.created_at,
        "replies": []
    }


@router.get("/blog/{blog_id}", response_model=List[CommentResponse])
async def get_blog_comments(blog_id: int, db: Session = Depends(get_db)):
    blog = db.query(Blog).filter(Blog.id == blog_id).first()
    if not blog:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Blog not found"
        )

    comments = db.query(Comment).options(
        joinedload(Comment.author)
    ).filter(Comment.blog_id == blog_id).order_by(Comment.created_at).all()

    return build_comment_tree(comments)


def delete_comment_recursive(db: Session, comment_id: int):
    """递归删除评论及其所有子评论"""
    children = db.query(Comment).filter(Comment.parent_id == comment_id).all()
    for child in children:
        delete_comment_recursive(db, child.id)

    comment = db.query(Comment).filter(Comment.id == comment_id).first()
    if comment:
        db.delete(comment)


@router.delete("/{comment_id}")
async def delete_comment(
        comment_id: int,
        current_user: User = Depends(get_current_user_required),
        db: Session = Depends(get_db)
):
    comment = db.query(Comment).filter(Comment.id == comment_id).first()
    if not comment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Comment not found"
        )

    if comment.author_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to delete this comment"
        )

    delete_comment_recursive(db, comment_id)
    db.commit()

    return {"message": "Comment deleted successfully"}
