from fastapi import APIRouter, Request, Depends, UploadFile, File
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session, joinedload
from app.db.session import get_db
from app.db.models import User, Applicant, Application, PassingScoreHistory
from app.core.session_store import active_sessions
from fastapi.responses import RedirectResponse, FileResponse
from app.utils.db_sync import sync_all_csvs
from app.utils.admission_algorithm import (
    calculate_passing_scores,
    get_statistics,
    get_admitted_applicants_details,
    save_passing_score_history,
    get_passing_score_history,
    get_history_by_day
)
from app.core.programs_config import PROGRAM_SEATS
from app.utils.pdf_report import generate_pdf_report
import os
from datetime import datetime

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
    """
    Синхронизирует данные из CSV файлов для указанного дня.

    Args:
        day: День в формате "DD.MM" (01.08, 02.08, 03.08, 04.08)

    Returns:
        JSON с результатом операции
    """
    duration = sync_all_csvs(db, day)
    return {"status": "success", "day": day, "duration": duration}

@router.post("/clear-database")
async def clear_database(db: Session = Depends(get_db)):
    """
    Полностью очищает базу данных от всех абитуриентов и заявлений.
    Используется для испытания №2 регламента.

    Returns:
        JSON с результатом операции
    """
    try:
        # Удаляем все заявления
        db.query(Application).delete()
        # Удаляем всех абитуриентов
        db.query(Applicant).delete()
        # Удаляем историю проходных баллов
        db.query(PassingScoreHistory).delete()
        db.commit()

        return {
            "status": "success",
            "message": "База данных успешно очищена"
        }
    except Exception as e:
        db.rollback()
        return {
            "status": "error",
            "message": f"Ошибка при очистке БД: {str(e)}"
        }

@router.get("/database-info")
def get_database_info(db: Session = Depends(get_db)):
    """
    Получает информацию о структуре базы данных.
    Используется для испытания №1 регламента.

    Returns:
        JSON с информацией о БД
    """
    from sqlalchemy import inspect
    from app.db.session import engine

    inspector = inspect(engine)
    tables = inspector.get_table_names()

    table_info = {}
    for table_name in tables:
        columns = inspector.get_columns(table_name)
        foreign_keys = inspector.get_foreign_keys(table_name)
        indexes = inspector.get_indexes(table_name)

        table_info[table_name] = {
            "columns": [{"name": col["name"], "type": str(col["type"])} for col in columns],
            "foreign_keys": foreign_keys,
            "indexes": [idx["name"] for idx in indexes]
        }

    # Получаем количество записей в каждой таблице
    counts = {
        "applicants": db.query(Applicant).count(),
        "applications": db.query(Application).count(),
        "users": db.query(User).count() if "users" in tables else 0,
        "passing_score_history": db.query(PassingScoreHistory).count() if "passing_score_history" in tables else 0
    }

    return {
        "tables": tables,
        "table_count": len(tables),
        "structure": table_info,
        "record_counts": counts
    }

@router.get("/applicants")
def list_applicants(
    request: Request,
    program: str = None,
    sort_by: str = None,
    order: str = "desc",
    page: int = 1,
    per_page: int = 100,
    db: Session = Depends(get_db),
    user: User | None = Depends(get_optional_user)
):
    # Оптимизация: используем joinedload для предзагрузки связанных applications
    # Это решает проблему N+1 query
    query = db.query(Applicant).options(joinedload(Applicant.applications))

    if program:
        # При фильтрации по программе используем distinct для избежания дубликатов
        query = query.join(Application).filter(Application.program == program).distinct()

    # Применяем сортировку
    if sort_by == "id":
        query = query.order_by(Applicant.id.desc() if order == "desc" else Applicant.id.asc())
    elif sort_by == "consent":
        query = query.order_by(Applicant.consent.desc() if order == "desc" else Applicant.consent.asc())
    elif sort_by == "physics":
        query = query.order_by(Applicant.physics.desc() if order == "desc" else Applicant.physics.asc())
    elif sort_by == "russian":
        query = query.order_by(Applicant.russian.desc() if order == "desc" else Applicant.russian.asc())
    elif sort_by == "math":
        query = query.order_by(Applicant.math.desc() if order == "desc" else Applicant.math.asc())
    elif sort_by == "achievement":
        query = query.order_by(Applicant.achievement.desc() if order == "desc" else Applicant.achievement.asc())
    elif sort_by == "total":
        query = query.order_by(Applicant.total.desc() if order == "desc" else Applicant.total.asc())
    else:
        # По умолчанию сортируем по ID
        query = query.order_by(Applicant.id.asc())

    # Подсчитываем общее количество записей
    total_count = query.count()

    # Применяем пагинацию
    offset = (page - 1) * per_page
    applicants = query.offset(offset).limit(per_page).all()

    # Вычисляем информацию о пагинации
    total_pages = (total_count + per_page - 1) // per_page
    has_prev = page > 1
    has_next = page < total_pages

    return templates.TemplateResponse("applicants.html", {
        "request": request,
        "applicants": applicants,
        "program": program,
        "sort_by": sort_by,
        "order": order,
        "user": user,
        "page": page,
        "per_page": per_page,
        "total_count": total_count,
        "total_pages": total_pages,
        "has_prev": has_prev,
        "has_next": has_next
    })

@router.get("/register")
def register_page(request: Request, user: User | None = Depends(get_optional_user)):
    if user:
        return RedirectResponse(url="/", status_code=303)
    return templates.TemplateResponse("auth/register.html", {"request": request, "user": user})

@router.get("/profile")
def profile_page(request: Request, user: User = Depends(get_optional_user)):
    return templates.TemplateResponse("profile.html", {"request": request, "user": user})

@router.get("/passing-scores")
def get_passing_scores(db: Session = Depends(get_db)):
    """
    Endpoint для получения проходных баллов на все программы.

    Returns:
        JSON с проходными баллами и информацией о зачисленных
    """
    results = calculate_passing_scores(db)
    return results

@router.get("/statistics")
def get_admission_statistics(db: Session = Depends(get_db)):
    """
    Endpoint для получения статистики по заявлениям.

    Returns:
        JSON со статистикой по всем программам
    """
    stats = get_statistics(db)
    return stats

@router.get("/admitted/{program}")
def get_admitted_list(program: str, db: Session = Depends(get_db)):
    """
    Endpoint для получения списка зачисленных абитуриентов на программу.

    Args:
        program: Код программы (PM, IVT, ITSS, IB)

    Returns:
        JSON со списком зачисленных абитуриентов
    """
    if program not in PROGRAM_SEATS:
        return {"error": "Invalid program code"}

    details = get_admitted_applicants_details(db, program)
    return {
        "program": program,
        "admitted": details,
        "count": len(details),
        "seats": PROGRAM_SEATS[program]
    }

@router.post("/save-history")
async def save_history(day: str = None, db: Session = Depends(get_db)):
    """
    Сохраняет текущие проходные баллы в историю.

    Args:
        day: День в формате "DD.MM" (опционально)

    Returns:
        JSON с результатом операции
    """
    try:
        save_passing_score_history(db, day)
        return {"status": "success", "message": "История проходных баллов сохранена", "day": day}
    except Exception as e:
        return {"status": "error", "message": str(e)}


@router.get("/history")
def get_history(program: str = None, db: Session = Depends(get_db)):
    """
    Получает историю проходных баллов.

    Args:
        program: Код программы для фильтрации (опционально)

    Returns:
        JSON со списком записей истории
    """
    history = get_passing_score_history(db, program)
    return {"history": history}


@router.get("/history-by-day")
def get_history_grouped(db: Session = Depends(get_db)):
    """
    Получает историю проходных баллов, сгруппированную по дням.

    Returns:
        JSON с историей, сгруппированной по дням
    """
    by_day = get_history_by_day(db)
    return {"history_by_day": by_day}


@router.get("/generate-report")
async def generate_report(db: Session = Depends(get_db)):
    """
    Генерирует PDF-отчет с данными о проходных баллах.

    Returns:
        FileResponse с PDF файлом
    """
    try:
        # Получаем все необходимые данные
        results = calculate_passing_scores(db)
        stats = get_statistics(db)
        history_by_day = get_history_by_day(db)

        # Получаем детали зачисленных для каждой программы
        admitted_details = {}
        for program in PROGRAM_SEATS.keys():
            admitted_details[program] = get_admitted_applicants_details(db, program)

        # Генерируем имя файла с временной меткой
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"reports/admission_report_{timestamp}.pdf"

        # Создаем директорию для отчетов, если её нет
        os.makedirs("reports", exist_ok=True)

        # Генерируем PDF
        pdf_path = generate_pdf_report(
            results=results,
            stats=stats,
            history_by_day=history_by_day,
            admitted_details=admitted_details,
            filename=filename
        )

        return FileResponse(
            pdf_path,
            media_type='application/pdf',
            filename=f"admission_report_{timestamp}.pdf"
        )
    except Exception as e:
        return {"status": "error", "message": str(e)}


@router.get("/dashboard")
def dashboard_page(request: Request, user: User | None = Depends(get_optional_user), db: Session = Depends(get_db)):
    """
    Страница дашборда с информацией о проходных баллах.
    """
    results = calculate_passing_scores(db)
    stats = get_statistics(db)
    history_by_day = get_history_by_day(db)

    return templates.TemplateResponse("dashboard.html", {
        "request": request,
        "user": user,
        "results": results,
        "stats": stats,
        "seats": PROGRAM_SEATS,
        "history": history_by_day
    })