import pandas as pd
from sqlalchemy.orm import Session
from app.db.models import Applicant, Application
import time


def load_csv_to_db(db: Session, file_path: str, program_name: str):
    start_time = time.time()
    df = pd.read_csv(file_path)

    csv_ids = [int(x) for x in df["ID"].unique()]
    existing_applicants = {a.id: a for a in db.query(Applicant).filter(Applicant.id.in_(csv_ids)).all()}
    existing_apps = {a.applicant_id: a for a in db.query(Application).filter(Application.applicant_id.in_(csv_ids), Application.program == program_name).all()}

    for _, row in df.iterrows():
        applicant_id = int(row["ID"])
        if applicant_id in existing_applicants:
            applicant = existing_applicants[applicant_id]
            applicant.consent = bool(row["Consent"])
            applicant.physics = int(row["Physics"])
            applicant.russian = int(row["Russian"])
            applicant.math = int(row["Math"])
            applicant.achievement = int(row["Achievement"])
            applicant.total = int(row["Total"])

            app = existing_apps.get(applicant_id)
            if app:
                app.priority = int(row["Priority"])
            else:
                new_app = Application(applicant_id=applicant_id, program=program_name, priority=int(row["Priority"]))
                db.add(new_app)
        else:
            new_applicant = Applicant(
                id=applicant_id,
                consent=bool(row["Consent"]),
                physics=int(row["Physics"]),
                russian=int(row["Russian"]),
                math=int(row["Math"]),
                achievement=int(row["Achievement"]),
                total=int(row["Total"])
            )
            db.add(new_applicant)
            db.flush()

            new_app = Application(applicant_id=applicant_id, program=program_name, priority=int(row["Priority"]))
            db.add(new_app)

    db.commit()
    
    from app.utils.admission_algorithm import save_passing_score_history
    try:
        save_passing_score_history(db, day)
    except Exception as e:
        print(f"Ошибка при автоматическом сохранении истории: {e}")

    end_time = time.time()
    print(f"Загрузка {file_path} завершена за {end_time - start_time:.2f} сек.")


def sync_all_csvs(db: Session, day: str):
    start_time = time.time()
    programs = ["PM", "IVT", "ITSS", "IB"]
    all_dfs = []
    for prog in programs:
        file_path = f"data/{day}_{prog}.csv"
        df = pd.read_csv(file_path)
        df["ProgramName"] = prog
        all_dfs.append(df)

    full_df = pd.concat(all_dfs)
    csv_ids = [int(x) for x in full_df["ID"].unique()]

    if csv_ids:
        all_db_ids = [a.id for a in db.query(Applicant.id).all()]
        ids_to_delete = list(set(all_db_ids) - set(csv_ids))

        chunk_size = 500
        for i in range(0, len(ids_to_delete), chunk_size):
            chunk = ids_to_delete[i:i + chunk_size]
            db.query(Application).filter(Application.applicant_id.in_(chunk)).delete(synchronize_session=False)
            db.query(Applicant).filter(Applicant.id.in_(chunk)).delete(synchronize_session=False)
    else:
        db.query(Applicant).delete(synchronize_session=False)

    grouped = full_df.groupby("ID")
    existing_applicants = {a.id: a for a in db.query(Applicant).filter(Applicant.id.in_(csv_ids)).all()}
    new_applicants_list = []

    for applicant_id, group in grouped:
        first_row = group.iloc[0]
        applicant_id = int(applicant_id)

        if applicant_id in existing_applicants:
            applicant = existing_applicants[applicant_id]
            applicant.consent = bool(first_row["Consent"])
            applicant.physics = int(first_row["Physics"])
            applicant.russian = int(first_row["Russian"])
            applicant.math = int(first_row["Math"])
            applicant.achievement = int(first_row["Achievement"])
            applicant.total = int(first_row["Total"])
        else:
            new_applicant = Applicant(
                id=applicant_id,
                consent=bool(first_row["Consent"]),
                physics=int(first_row["Physics"]),
                russian=int(first_row["Russian"]),
                math=int(first_row["Math"]),
                achievement=int(first_row["Achievement"]),
                total=int(first_row["Total"])
            )
            new_applicants_list.append(new_applicant)

    if new_applicants_list:
        db.add_all(new_applicants_list)
        db.flush()

    existing_apps = db.query(Application).filter(Application.applicant_id.in_(csv_ids)).all()
    app_map = {(a.applicant_id, a.program): a for a in existing_apps}
    new_apps_list = []

    for applicant_id, group in grouped:
        applicant_id = int(applicant_id)
        csv_programs = set([str(x) for x in group["ProgramName"].unique()])

        for prog in programs:
            if (applicant_id, prog) in app_map and prog not in csv_programs:
                db.delete(app_map[(applicant_id, prog)])
                del app_map[(applicant_id, prog)]

        for _, row in group.iterrows():
            prog_name = str(row["ProgramName"])
            if (applicant_id, prog_name) in app_map:
                app_obj = app_map[(applicant_id, prog_name)]
                app_obj.priority = int(row["Priority"])
            else:
                new_app = Application(
                    applicant_id=applicant_id,
                    program=prog_name,
                    priority=int(row["Priority"])
                )
                new_apps_list.append(new_app)

    if new_apps_list:
        db.add_all(new_apps_list)

    db.commit()

    from app.utils.admission_algorithm import save_passing_score_history
    try:
        save_passing_score_history(db, day)
    except Exception as e:
        print(f"Ошибка при автоматическом сохранении истории: {e}")

    end_time = time.time()
    print(f"Синхронизация за {day} завершена за {end_time - start_time:.2f} сек.")
    return end_time - start_time
