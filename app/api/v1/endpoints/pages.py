from fastapi import APIRouter, Request, Depends
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session, joinedload
from app.db.session import get_db
from app.db.models import Applicant, Application, PassingScoreHistory
from fastapi.responses import FileResponse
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
import traceback
from datetime import datetime

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")


@router.get("/")
def index(request: Request, db: Session = Depends(get_db)):
    applicants_count = db.query(Applicant).count()
    return templates.TemplateResponse("index.html", {
        "request": request,
        "applicants_count": applicants_count
    })


@router.post("/sync/{day}")
async def sync_data(day: str, db: Session = Depends(get_db)):
    duration = sync_all_csvs(db, day)
    return {"status": "success", "day": day, "duration": duration}


@router.post("/clear-database")
async def clear_database(db: Session = Depends(get_db)):
    try:
        db.query(Application).delete()
        db.query(Applicant).delete()
        db.query(PassingScoreHistory).delete()
        db.commit()
        return {"status": "success", "message": "База данных успешно очищена"}
    except Exception as e:
        db.rollback()
        return {"status": "error", "message": f"Ошибка при очистке БД: {str(e)}"}


@router.get("/database-info")
def get_database_info(db: Session = Depends(get_db)):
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

    counts = {
        "applicants": db.query(Applicant).count(),
        "applications": db.query(Application).count(),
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
    db: Session = Depends(get_db)
):
    query = db.query(Applicant).options(joinedload(Applicant.applications))

    if program:
        query = query.join(Application).filter(Application.program == program).distinct()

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
        query = query.order_by(Applicant.id.asc())

    total_count = query.count()
    offset = (page - 1) * per_page
    applicants = query.offset(offset).limit(per_page).all()

    total_pages = (total_count + per_page - 1) // per_page
    has_prev = page > 1
    has_next = page < total_pages

    programs = sorted(PROGRAM_SEATS.keys())

    return templates.TemplateResponse("applicants.html", {
        "request": request,
        "applicants": applicants,
        "programs": programs,
        "program": program,
        "sort_by": sort_by,
        "order": order,
        "page": page,
        "per_page": per_page,
        "total_count": total_count,
        "total_pages": total_pages,
        "has_prev": has_prev,
        "has_next": has_next
    })


@router.get("/passing-scores")
def get_passing_scores(db: Session = Depends(get_db)):
    results = calculate_passing_scores(db)
    return results


@router.get("/statistics")
def get_admission_statistics(db: Session = Depends(get_db)):
    stats = get_statistics(db)
    return stats


@router.get("/admitted/{program}")
def get_admitted_list(program: str, db: Session = Depends(get_db)):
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
    try:
        save_passing_score_history(db, day)
        return {"status": "success", "message": "История проходных баллов сохранена", "day": day}
    except Exception as e:
        return {"status": "error", "message": str(e)}


@router.get("/history")
def get_history(program: str = None, db: Session = Depends(get_db)):
    history = get_passing_score_history(db, program)
    return {"history": history}


@router.get("/history-by-day")
def get_history_grouped(db: Session = Depends(get_db)):
    by_day = get_history_by_day(db)
    return {"history_by_day": by_day}


@router.get("/generate-report")
async def generate_report(db: Session = Depends(get_db)):
    try:
        results = calculate_passing_scores(db)
        stats = get_statistics(db)
        history_by_day = get_history_by_day(db)

        admitted_details = {}
        for program in PROGRAM_SEATS.keys():
            admitted_details[program] = get_admitted_applicants_details(db, program)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Use absolute path for reliability
        current_file = os.path.abspath(__file__)
        # app/api/v1/endpoints/pages.py -> app/api/v1/endpoints -> app/api/v1 -> app/api -> app -> root
        base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(current_file)))))
        reports_dir = os.path.join(base_dir, "reports")
        os.makedirs(reports_dir, exist_ok=True)
        
        filename = os.path.join(reports_dir, f"admission_report_{timestamp}.pdf")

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
        traceback.print_exc()
        return {"status": "error", "message": f"Ошибка при генерации отчета: {str(e)}"}


@router.get("/dashboard")
def dashboard_page(request: Request, db: Session = Depends(get_db)):
    results = calculate_passing_scores(db)
    stats = get_statistics(db)
    history_by_day = get_history_by_day(db)

    return templates.TemplateResponse("dashboard.html", {
        "request": request,
        "results": results,
        "stats": stats,
        "seats": PROGRAM_SEATS,
        "history": history_by_day
    })
