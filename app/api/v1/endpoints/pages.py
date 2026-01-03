from fastapi import APIRouter, Request, Depends, UploadFile, File
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.db.models import User, Applicant, Application
from app.core.session_store import active_sessions
from fastapi.responses import RedirectResponse
from app.utils.db_sync import sync_all_csvs
import os

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")

def get_optional_user(request: Request, db: Session = Depends(get_db)) -> User | None:
    session_id = request.cookies.get("session_id")
    if not session_id:
        return None
    try:
        user_id = int(session_id)
    except (ValueError, TypeError):
        return None
    if user_id not in active_sessions:
        return None
    return db.query(User).filter(User.id == user_id).first()

@router.get("/")
def index(request: Request, user: User | None = Depends(get_optional_user), db: Session = Depends(get_db)):
    applicants_count = db.query(Applicant).count()
    return templates.TemplateResponse("index.html", {
        "request": request, 
        "user": user,
        "applicants_count": applicants_count
    })

@router.post("/sync/{day}")
async def sync_data(day: str, db: Session = Depends(get_db)):
    duration = sync_all_csvs(db, day)
    return {"status": "success", "day": day, "duration": duration}

@router.get("/applicants")
def list_applicants(request: Request, program: str = None, db: Session = Depends(get_db), user: User | None = Depends(get_optional_user)):
    query = db.query(Applicant)
    if program:
        query = query.join(Application).filter(Application.program == program)
    
    applicants = query.all()
    return templates.TemplateResponse("applicants.html", {
        "request": request, 
        "applicants": applicants,
        "program": program,
        "user": user
    })

@router.get("/register")
def register_page(request: Request, user: User | None = Depends(get_optional_user)):
    if user:
        return RedirectResponse(url="/", status_code=303)
    return templates.TemplateResponse("auth/register.html", {"request": request, "user": user})

@router.get("/profile")
def profile_page(request: Request, user: User = Depends(get_optional_user)):
    return templates.TemplateResponse("profile.html", {"request": request, "user": user})