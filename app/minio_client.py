from minio import Minio
from minio.error import S3Error
from fastapi import UploadFile, HTTPException
from .config import settings
import uuid
from datetime import datetime
import io
import urllib3


def get_minio_client() -> Minio:
    """Get MinIO client instance with timeout"""
    # Create HTTP client with timeout
    http_client = urllib3.PoolManager(
        timeout=urllib3.Timeout(connect=5.0, read=10.0),
        retries=urllib3.Retry(total=1, backoff_factor=0.2)
    )
    return Minio(
        settings.MINIO_ENDPOINT,
        access_key=settings.MINIO_ACCESS_KEY,
        secret_key=settings.MINIO_SECRET_KEY,
        secure=settings.MINIO_SECURE,
        http_client=http_client
    )


def ensure_bucket_exists(client: Minio, bucket_name: str):
    """Ensure the bucket exists, create if not"""
    try:
        if not client.bucket_exists(bucket_name):
            client.make_bucket(bucket_name)
            # Set bucket policy to public read
            policy = f'''{{
                "Version": "2012-10-17",
                "Statement": [
                    {{
                        "Effect": "Allow",
                        "Principal": {{"AWS": ["*"]}},
                        "Action": ["s3:GetObject"],
                        "Resource": ["arn:aws:s3:::{bucket_name}/*"]
                    }}
                ]
            }}'''
            client.set_bucket_policy(bucket_name, policy)
    except S3Error as e:
        print(f"Error ensuring bucket exists: {e}")


def generate_unique_filename(original_filename: str) -> str:
    """Generate a unique filename with timestamp and UUID"""
    ext = original_filename.rsplit('.', 1)[-1] if '.' in original_filename else 'jpg'
    timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
    unique_id = uuid.uuid4().hex[:8]
    return f"{timestamp}_{unique_id}.{ext}"


async def upload_file_to_minio(
    file: UploadFile,
    bucket_name: str,
    allowed_types: list = None
) -> str:
    """
    Upload a file to MinIO and return the public URL
    
    Args:
        file: The uploaded file
        bucket_name: The target bucket name
        allowed_types: List of allowed content types
    
    Returns:
        The public URL of the uploaded file
    """
    if allowed_types is None:
        allowed_types = ['image/jpeg', 'image/png', 'image/gif', 'image/webp']
    
    # Validate file type
    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=400,
            detail=f"不支持的文件类型。允许的类型: {', '.join(allowed_types)}"
        )
    
    # Read file content
    content = await file.read()
    file_size = len(content)
    
    # Validate file size (max 5MB)
    max_size = 30 * 1024 * 1024  # 5MB
    if file_size > max_size:
        raise HTTPException(
            status_code=400,
            detail="文件大小不能超过 30MB"
        )
    
    # Generate unique filename
    filename = generate_unique_filename(file.filename)
    
    try:
        client = get_minio_client()
        ensure_bucket_exists(client, bucket_name)
        
        # Upload file
        client.put_object(
            bucket_name,
            filename,
            io.BytesIO(content),
            length=file_size,
            content_type=file.content_type
        )
        
        # Return the public URL
        file_url = f"{settings.MINIO_URL}/{bucket_name}/{filename}"
        return file_url
        
    except S3Error as e:
        raise HTTPException(
            status_code=500,
            detail=f"上传文件失败: {str(e)}"
        )


async def upload_avatar(file: UploadFile) -> str:
    """Upload an avatar image"""
    return await upload_file_to_minio(
        file,
        settings.MINIO_AVATAR_BUCKET,
        allowed_types=['image/jpeg', 'image/png', 'image/gif', 'image/webp']
    )


async def upload_cover(file: UploadFile) -> str:
    """Upload a blog cover image"""
    return await upload_file_to_minio(
        file,
        settings.MINIO_COVER_BUCKET,
        allowed_types=['image/jpeg', 'image/png', 'image/gif', 'image/webp']
    )
