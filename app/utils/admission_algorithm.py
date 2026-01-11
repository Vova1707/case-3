

from sqlalchemy.orm import Session, joinedload
from app.db.models import Applicant, Application, PassingScoreHistory
from typing import Dict, List, Tuple, Optional
from datetime import datetime
from app.core.programs_config import load_programs_config

# Загружаем конфигурацию программ из JSON файла
# Теперь можно изменить количество мест и программы в programs_config.json
# без изменения кода!
PROGRAM_SEATS = load_programs_config()


def calculate_passing_scores(db: Session) -> Dict[str, Dict]:
    """
    Рассчитывает проходные баллы для всех образовательных программ.

    Args:
        db: Сессия базы данных

    Returns:
        Словарь с информацией о каждой программе:
        {
            "PM": {
                "passing_score": 285 или "НЕДОБОР",
                "admitted_count": 40,
                "seats": 40,
                "admitted_applicants": [список ID зачисленных]
            },
            ...
        }
    """
    results = {}

    # Получаем всех абитуриентов с согласием
    # Оптимизация: используем joinedload для предзагрузки applications
    applicants_with_consent = db.query(Applicant).options(
        joinedload(Applicant.applications)
    ).filter(
        Applicant.consent == True
    ).all()

    # Создаем словарь: applicant_id -> {данные абитуриента}
    applicant_data = {}
    for applicant in applicants_with_consent:
        applicant_data[applicant.id] = {
            "id": applicant.id,
            "total": applicant.total,
            "applications": {}  # program -> priority
        }

        # Получаем все заявления этого абитуриента
        for app in applicant.applications:
            applicant_data[applicant.id]["applications"][app.program] = app.priority

    # Распределяем места
    admitted = distribute_seats(applicant_data, PROGRAM_SEATS)

    # Формируем результаты
    for program, seats in PROGRAM_SEATS.items():
        admitted_ids = admitted[program]

        if len(admitted_ids) == 0:
            results[program] = {
                "passing_score": "НЕДОБОР",
                "admitted_count": 0,
                "seats": seats,
                "admitted_applicants": []
            }
        elif len(admitted_ids) < seats:
            results[program] = {
                "passing_score": "НЕДОБОР",
                "admitted_count": len(admitted_ids),
                "seats": seats,
                "admitted_applicants": admitted_ids
            }
        else:
            # Находим проходной балл (балл последнего зачисленного)
            admitted_totals = [applicant_data[aid]["total"] for aid in admitted_ids]
            passing_score = min(admitted_totals)

            results[program] = {
                "passing_score": passing_score,
                "admitted_count": len(admitted_ids),
                "seats": seats,
                "admitted_applicants": admitted_ids
            }

    return results


def distribute_seats(
    applicant_data: Dict[int, Dict],
    program_seats: Dict[str, int]
) -> Dict[str, List[int]]:
    """
    Распределяет места на программы с учетом приоритетов.

    Алгоритм:
    1. Сортируем абитуриентов по убыванию баллов
    2. Для каждого абитуриента проходим по его программам от высшего к низшему приоритету
    3. Если на программе есть свободное место - зачисляем

    Args:
        applicant_data: Словарь с данными абитуриентов
        program_seats: Количество мест на каждой программе

    Returns:
        Словарь: {program: [список ID зачисленных абитуриентов]}
    """
    # Инициализируем результат
    admitted = {program: [] for program in program_seats.keys()}

    # Сортируем абитуриентов по убыванию баллов
    sorted_applicants = sorted(
        applicant_data.items(),
        key=lambda x: x[1]["total"],
        reverse=True
    )

    # Распределяем места
    for applicant_id, data in sorted_applicants:
        # Получаем программы абитуриента, отсортированные по приоритету
        programs = data["applications"]
        if not programs:
            continue

        # Сортируем программы по приоритету (1 - высший приоритет)
        sorted_programs = sorted(
            programs.items(),
            key=lambda x: x[1]  # x[1] - это priority
        )

        # Пытаемся зачислить на программу с наивысшим приоритетом, где есть место
        for program, priority in sorted_programs:
            if len(admitted[program]) < program_seats[program]:
                admitted[program].append(applicant_id)
                break  # Абитуриент может быть зачислен только на одну программу

    return admitted


def get_statistics(db: Session) -> Dict[str, Dict]:
    """
    Получает статистику по заявлениям для каждой программы.

    Returns:
        Словарь со статистикой:
        {
            "PM": {
                "total_applications": 1240,
                "priority_1": 500,
                "priority_2": 300,
                "priority_3": 250,
                "priority_4": 190,
                "admitted_priority_1": 35,
                "admitted_priority_2": 5,
                ...
            },
            ...
        }
    """
    programs = ["PM", "IVT", "ITSS", "IB"]
    stats = {}

    # Получаем результаты распределения
    results = calculate_passing_scores(db)

    for program in programs:
        # Получаем все заявления на эту программу
        applications = db.query(Application).filter(
            Application.program == program
        ).all()

        # Считаем статистику по приоритетам
        priority_counts = {1: 0, 2: 0, 3: 0, 4: 0}
        admitted_priority_counts = {1: 0, 2: 0, 3: 0, 4: 0}

        admitted_ids = set(results[program]["admitted_applicants"])

        for app in applications:
            if app.priority in priority_counts:
                priority_counts[app.priority] += 1

                if app.applicant_id in admitted_ids:
                    admitted_priority_counts[app.priority] += 1

        stats[program] = {
            "total_applications": len(applications),
            "priority_1": priority_counts[1],
            "priority_2": priority_counts[2],
            "priority_3": priority_counts[3],
            "priority_4": priority_counts[4],
            "admitted_priority_1": admitted_priority_counts[1],
            "admitted_priority_2": admitted_priority_counts[2],
            "admitted_priority_3": admitted_priority_counts[3],
            "admitted_priority_4": admitted_priority_counts[4],
        }

    return stats


def get_admitted_applicants_details(db: Session, program: str) -> List[Dict]:
    """
    Получает детальную информацию о зачисленных абитуриентах для программы.

    Args:
        db: Сессия базы данных
        program: Код программы (PM, IVT, ITSS, IB)

    Returns:
        Список словарей с информацией об абитуриентах
    """
    results = calculate_passing_scores(db)
    admitted_ids = results[program]["admitted_applicants"]

    if not admitted_ids:
        return []

    # Оптимизация: запрашиваем только нужные поля
    applicants = db.query(Applicant).filter(
        Applicant.id.in_(admitted_ids)
    ).all()

    details = []
    for applicant in applicants:
        details.append({
            "id": applicant.id,
            "total": applicant.total,
            "physics": applicant.physics,
            "russian": applicant.russian,
            "math": applicant.math,
            "achievement": applicant.achievement
        })

    # Сортируем по убыванию баллов
    details.sort(key=lambda x: x["total"], reverse=True)

    return details


def save_passing_score_history(db: Session, day: str = None) -> None:
    """
    Сохраняет текущие проходные баллы в историю.

    Args:
        db: Сессия базы данных
        day: День в формате "DD.MM" (опционально)
    """
    results = calculate_passing_scores(db)

    for program, data in results.items():
        history_entry = PassingScoreHistory(
            program=program,
            passing_score=data["passing_score"] if isinstance(data["passing_score"], (int, float)) else None,
            admitted_count=data["admitted_count"],
            seats=data["seats"],
            timestamp=datetime.utcnow(),
            day=day
        )
        db.add(history_entry)

    db.commit()


def get_passing_score_history(db: Session, program: str = None) -> List[Dict]:
    """
    Получает историю проходных баллов.

    Args:
        db: Сессия базы данных
        program: Код программы (опционально, для фильтрации)

    Returns:
        Список записей истории
    """
    query = db.query(PassingScoreHistory)

    if program:
        query = query.filter(PassingScoreHistory.program == program)

    history = query.order_by(PassingScoreHistory.timestamp.desc()).all()

    return [
        {
            "id": entry.id,
            "program": entry.program,
            "passing_score": entry.passing_score,
            "admitted_count": entry.admitted_count,
            "seats": entry.seats,
            "timestamp": entry.timestamp.isoformat() if entry.timestamp else None,
            "day": entry.day
        }
        for entry in history
    ]


def get_history_by_day(db: Session) -> Dict[str, List[Dict]]:
    """
    Группирует историю проходных баллов по дням.

    Args:
        db: Сессия базы данных

    Returns:
        Словарь: {day: [список записей для этого дня]}
    """
    history = db.query(PassingScoreHistory).order_by(PassingScoreHistory.timestamp.asc()).all()

    by_day = {}
    for entry in history:
        day = entry.day or "unknown"
        if day not in by_day:
            by_day[day] = []

        by_day[day].append({
            "program": entry.program,
            "passing_score": entry.passing_score,
            "admitted_count": entry.admitted_count,
            "seats": entry.seats,
            "timestamp": entry.timestamp.isoformat() if entry.timestamp else None
        })

    return by_day
