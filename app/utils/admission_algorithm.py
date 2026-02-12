from sqlalchemy.orm import Session, joinedload
from app.db.models import Applicant, Application, PassingScoreHistory
from typing import Dict, List
from datetime import datetime
from app.core.programs_config import load_programs_config

PROGRAM_SEATS = load_programs_config()


def calculate_passing_scores(db: Session) -> Dict[str, Dict]:
    results = {}

    applicants_with_consent = db.query(Applicant).options(
        joinedload(Applicant.applications)
    ).filter(
        Applicant.consent == True
    ).all()

    applicant_data = {}
    for applicant in applicants_with_consent:
        applicant_data[applicant.id] = {
            "id": applicant.id,
            "total": applicant.total,
            "applications": {}
        }

        for app in applicant.applications:
            applicant_data[applicant.id]["applications"][app.program] = app.priority

    admitted = distribute_seats(applicant_data, PROGRAM_SEATS)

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
    admitted = {program: [] for program in program_seats.keys()}

    sorted_applicants = sorted(
        applicant_data.items(),
        key=lambda x: x[1]["total"],
        reverse=True
    )

    for applicant_id, data in sorted_applicants:
        programs = data["applications"]
        if not programs:
            continue

        sorted_programs = sorted(
            programs.items(),
            key=lambda x: x[1]
        )

        for program, priority in sorted_programs:
            if len(admitted[program]) < program_seats[program]:
                admitted[program].append(applicant_id)
                break

    return admitted


def get_statistics(db: Session) -> Dict[str, Dict]:
    stats = {}

    results = calculate_passing_scores(db)

    for program in PROGRAM_SEATS.keys():
        applications = db.query(Application).filter(
            Application.program == program
        ).all()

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
    results = calculate_passing_scores(db)
    admitted_ids = results[program]["admitted_applicants"]

    if not admitted_ids:
        return []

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

    details.sort(key=lambda x: x["total"], reverse=True)

    return details


def save_passing_score_history(db: Session, day: str = None) -> None:
    results = calculate_passing_scores(db)
    
    if not day:
        day = datetime.now().strftime("%d.%m %H:%M")

    db.query(PassingScoreHistory).filter(PassingScoreHistory.day == day).delete()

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
            "timestamp": entry.timestamp.isoformat() if entry.timestamp else None,
            "day": entry.day
        })

    return by_day
