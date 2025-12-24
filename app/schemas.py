from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import datetime


# User Schemas
class UserBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr


class UserCreate(UserBase):
    password: str = Field(..., min_length=6)


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserUpdate(BaseModel):
    username: Optional[str] = Field(None, min_length=3, max_length=50)
    bio: Optional[str] = Field(None, max_length=500)
    avatar: Optional[str] = None


class UserResponse(UserBase):
    id: int
    avatar: str
    bio: str
    created_at: datetime
    is_admin: bool = False
    class Config:
        from_attributes = True


class UserBriefResponse(BaseModel):
    id: int
    username: str
    avatar: str
    
    class Config:
        from_attributes = True


# Blog Schemas
class BlogBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    content: str = Field(..., min_length=1)
    summary: Optional[str] = Field(None, max_length=500)
    cover_image: Optional[str] = None
    is_published: bool = True


class BlogCreate(BlogBase):
    tag_ids: Optional[List[int]] = []


class BlogUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    content: Optional[str] = Field(None, min_length=1)
    summary: Optional[str] = Field(None, max_length=500)
    cover_image: Optional[str] = None
    is_published: Optional[bool] = None
    tag_ids: Optional[List[int]] = None


class BlogResponse(BlogBase):
    id: int
    author_id: int
    author: UserBriefResponse
    created_at: datetime
    updated_at: datetime
    view_count: int
    like_count: int = 0
    comment_count: int = 0
    is_liked: bool = False
    tags: List["TagResponse"] = []
    
    class Config:
        from_attributes = True


class BlogListResponse(BaseModel):
    id: int
    title: str
    summary: str
    cover_image: str
    author: UserBriefResponse
    created_at: datetime
    view_count: int
    like_count: int = 0
    comment_count: int = 0
    tags: List["TagResponse"] = []
    
    class Config:
        from_attributes = True


# Comment Schemas
class CommentBase(BaseModel):
    content: str = Field(..., min_length=1, max_length=2000)


class CommentCreate(CommentBase):
    parent_id: Optional[int] = None


class CommentResponse(CommentBase):
    id: int
    blog_id: int
    author: UserBriefResponse
    parent_id: Optional[int]
    created_at: datetime
    replies: List["CommentResponse"] = []
    
    class Config:
        from_attributes = True


# Token Schemas
class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    user_id: Optional[int] = None


# Tag Schemas
class TagBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=50)
    color: Optional[str] = "#d3e3fd"


class TagCreate(TagBase):
    pass


class TagResponse(TagBase):
    id: int
    
    class Config:
        from_attributes = True


# Response Schemas
class MessageResponse(BaseModel):
    message: str


class PaginatedResponse(BaseModel):
    items: List
    total: int
    page: int
    page_size: int
    total_pages: int


# Rebuild models with forward references
BlogResponse.model_rebuild()
BlogListResponse.model_rebuild()
