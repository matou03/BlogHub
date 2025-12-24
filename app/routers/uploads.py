from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..auth import get_current_user
from ..models import User
from ..minio_client import upload_avatar, upload_cover

router = APIRouter(prefix="/api/upload", tags=["uploads"])


@router.post("/avatar")
async def upload_avatar_image(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Upload user avatar and update user profile"""
    if not current_user:
        raise HTTPException(status_code=401, detail="请先登录")
    
    # Upload to MinIO
    avatar_url = await upload_avatar(file)
    
    # Update user avatar in database
    current_user.avatar = avatar_url
    db.commit()
    
    return {"url": avatar_url, "message": "头像上传成功"}


@router.post("/cover")
async def upload_cover_image(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user)
):
    """Upload blog cover image"""
    if not current_user:
        raise HTTPException(status_code=401, detail="请先登录")
    
    # Upload to MinIO
    cover_url = await upload_cover(file)
    
    return {"url": cover_url, "message": "封面上传成功"}
