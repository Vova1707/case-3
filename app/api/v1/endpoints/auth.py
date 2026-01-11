from fastapi import APIRouter, Request, Form, Depends, BackgroundTasks
from fastapi.responses import RedirectResponse, HTMLResponse
from fastapi.templating import Jinja2Templates

from sqlalchemy.orm import Session

from passlib.context import CryptContext

from app.db.session import get_db
from app.db.models import User

from app.core.session_store import active_sessions
from app.core.security import get_password_hash, verify_password, generate_verification_token

from app.utils.email import send_verification_email, send_reset_password_email


from app.api.v1.deps import get_current_user


router = APIRouter()
pwd_context = CryptContext(schemes=["argon2"], deprecated="auto")
templates = Jinja2Templates(directory="app/templates/")



@router.get("/register", response_class=HTMLResponse)
def register_page(request: Request):
    return templates.TemplateResponse("auth/register.html", {"request": request})


@router.post("/register", response_class=HTMLResponse)
async def register(
    request: Request,
    background_tasks: BackgroundTasks,
    username: str = Form(...),
    email: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db)
):

    if db.query(User).filter(User.email == email).first():
        return templates.TemplateResponse("auth/register.html", {"request": request, "text": "Пользователь уже зарегистрирован"})

    hashed_pw = get_password_hash(password)
    user = User(username=username, email=email, hashed_password=hashed_pw)
    db.add(user)
    db.commit()
    db.refresh(user)

    # Отправляем письмо с подтверждением
    token = generate_verification_token(email)
    background_tasks.add_task(send_verification_email, email, token)

    active_sessions.add(user.id)
    response = RedirectResponse(url="/profile", status_code=303)
    response.set_cookie(key="session_id", value=str(user.id), httponly=True, samesite="lax")
    return response


@router.get("/login", response_class=HTMLResponse)
def login_page(request: Request):
    return templates.TemplateResponse("auth/login.html", {"request": request})


@router.post("/login", response_class=HTMLResponse)
def login(
    request: Request,
    email: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.email == email).first()


    if not user or not verify_password(password, user.hashed_password):
        return templates.TemplateResponse("auth/return_login.html", {"request": request, "text": "Неверный логин или пароль"})

    active_sessions.add(user.id)
    response = RedirectResponse(url="/", status_code=303)
    response.set_cookie(key="session_id", value=str(user.id), httponly=True, samesite="lax")
    return response



@router.get("/verify-email", response_class=HTMLResponse)
def verify_email(request: Request, token: str, db: Session = Depends(get_db)):
    from app.core.security import verify_token
    email = verify_token(token)
    if not email:
        return templates.TemplateResponse("auth/return_login.html", {"request": request, "text": "Ссылка недействительна"}, status_code=400)

    user = db.query(User).filter(User.email == email).first()
    if not user:
        return templates.TemplateResponse("auth/return_login.html", {"request": request, "text": "Пользователь не найден"}, status_code=404)

    if user.is_verified:
        return templates.TemplateResponse("auth/return_login.html", {"request": request, "text": "Email уже подтверждён!", "user": user})

    user.is_verified = True
    db.commit()

    return templates.TemplateResponse("auth/return_login.html", {"request": request, "text": "Email успешно подтверждён!", "user": user})


@router.post("/logout", response_class=HTMLResponse)
def logout(request: Request):
    session_id = request.cookies.get("session_id")
    if session_id and session_id.isdigit():
        user_id = int(session_id)
        active_sessions.discard(user_id)    

    response = RedirectResponse(url="/", status_code=303)
    response.delete_cookie("session_id")
    return response




from app.core.security import generate_password_reset_token, verify_password_reset_token

@router.get("/forgot-password", response_class=HTMLResponse)
def forgot_password_page(request: Request):
    return templates.TemplateResponse("auth/forgot_password.html", {"request": request})

@router.post("/forgot-password", response_class=HTMLResponse)
async def forgot_password(
    request: Request,
    email: str = Form(...),
    background_tasks: BackgroundTasks = None,
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.email == email).first()
    if user:
        token = generate_password_reset_token(email)
        background_tasks.add_task(send_reset_password_email, email, token)

    return templates.TemplateResponse("auth/return_login.html", {"request": request, "text": "Письмо отправлено на почту"})



@router.get("/reset-password", response_class=HTMLResponse)
def reset_password_page(request: Request, token: str):

    email = verify_password_reset_token(token)
    if not email:
        return templates.TemplateResponse("auth/return_login.html", {"request": request, "text": "Ссылка недействительна"})
    
    return templates.TemplateResponse("auth/reset_password.html", {"request": request, "token": token})



@router.post("/reset-password", response_class=HTMLResponse)
def reset_password(
    request: Request,
    token: str = Form(...),
    new_password: str = Form(...),
    db: Session = Depends(get_db)
):
    print
    email = verify_password_reset_token(token)
    if not email:
        return templates.TemplateResponse("auth/return_login.html", {"request": request, "text": "Ссылка недействительна"})

    user = db.query(User).filter(User.email == email).first()
    if not user:
        return templates.TemplateResponse("auth/return_login.html", {"request": request, "text": "Пользователь не найден"}, status_code=404)

    hashed_pw = get_password_hash(new_password)
    user.hashed_password = hashed_pw
    db.commit()

    return templates.TemplateResponse("auth/return_login.html", {"request": request, "text": "Пароль успешно изменён!"})


@router.post("/request-verification", response_class=HTMLResponse)
async def request_verification(
    request: Request,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    if user.is_verified:
        return templates.TemplateResponse("auth/return_login.html", {"request": request, "text": "Email уже подтверждён!", "user": user})

    token = generate_verification_token(user.email)
    background_tasks.add_task(send_verification_email, user.email, token)

    return templates.TemplateResponse("auth/return_login.html", {"request": request, "text": "Письмо с подтверждением отправлено на вашу почту.", "user": user})