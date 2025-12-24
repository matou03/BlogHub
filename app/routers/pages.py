from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from typing import Optional
from app.database import get_db
from app.models import User
from app.auth import get_current_user

router = APIRouter(tags=["pages"])
templates = Jinja2Templates(directory="app/templates")


@router.get("/", response_class=HTMLResponse)
async def home(request: Request, current_user: Optional[User] = Depends(get_current_user)):
    return templates.TemplateResponse("index.html", {
        "request": request,
        "user": current_user
    })


@router.get("/login", response_class=HTMLResponse)
async def login_page(request: Request, current_user: Optional[User] = Depends(get_current_user)):
    return templates.TemplateResponse("login.html", {
        "request": request,
        "user": current_user
    })


@router.get("/register", response_class=HTMLResponse)
async def register_page(request: Request, current_user: Optional[User] = Depends(get_current_user)):
    return templates.TemplateResponse("register.html", {
        "request": request,
        "user": current_user
    })


@router.get("/blog/new", response_class=HTMLResponse)
async def new_blog_page(request: Request, current_user: Optional[User] = Depends(get_current_user)):
    return templates.TemplateResponse("blog_editor.html", {
        "request": request,
        "user": current_user,
        "blog": None
    })


@router.get("/blog/{blog_id}", response_class=HTMLResponse)
async def blog_detail_page(
    request: Request,
    blog_id: int,
    current_user: Optional[User] = Depends(get_current_user)
):
    return templates.TemplateResponse("blog_detail.html", {
        "request": request,
        "user": current_user,
        "blog_id": blog_id
    })


@router.get("/blog/{blog_id}/edit", response_class=HTMLResponse)
async def edit_blog_page(
    request: Request,
    blog_id: int,
    current_user: Optional[User] = Depends(get_current_user)
):
    return templates.TemplateResponse("blog_editor.html", {
        "request": request,
        "user": current_user,
        "blog_id": blog_id
    })


@router.get("/my-blogs", response_class=HTMLResponse)
async def my_blogs_page(request: Request, current_user: Optional[User] = Depends(get_current_user)):
    return templates.TemplateResponse("my_blogs.html", {
        "request": request,
        "user": current_user
    })


@router.get("/my-likes", response_class=HTMLResponse)
async def my_likes_page(request: Request, current_user: Optional[User] = Depends(get_current_user)):
    return templates.TemplateResponse("my_likes.html", {
        "request": request,
        "user": current_user
    })


@router.get("/profile", response_class=HTMLResponse)
async def profile_page(request: Request, current_user: Optional[User] = Depends(get_current_user)):
    return templates.TemplateResponse("profile.html", {
        "request": request,
        "user": current_user
    })


@router.get("/user/{user_id}", response_class=HTMLResponse)
async def user_profile_page(
    request: Request,
    user_id: int,
    current_user: Optional[User] = Depends(get_current_user)
):
    return templates.TemplateResponse("user_profile.html", {
        "request": request,
        "user": current_user,
        "profile_user_id": user_id
    })


@router.get("/admin", response_class=HTMLResponse)
async def admin_page(request: Request, current_user: Optional[User] = Depends(get_current_user)):
    return templates.TemplateResponse("admin.html", {
        "request": request,
        "user": current_user
    })
