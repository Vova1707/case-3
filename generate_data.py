import pandas as pd
import numpy as np
import os
import random

DAYS = ["01.08", "02.08", "03.08", "04.08"]
PROGRAMS = ["PM", "IVT", "ITSS", "IB"]
SEATS = {"PM": 40, "IVT": 50, "ITSS": 30, "IB": 20}

TOTAL_COUNTS = {
    "01.08": {"PM": 60, "IVT": 100, "ITSS": 50, "IB": 70},
    "02.08": {"PM": 380, "IVT": 370, "ITSS": 350, "IB": 260},
    "03.08": {"PM": 1000, "IVT": 1150, "ITSS": 1050, "IB": 800},
    "04.08": {"PM": 1240, "IVT": 1390, "ITSS": 1240, "IB": 1190},
}

INTERSECTIONS_2 = {
    "01.08": {"PM-IVT": 22, "PM-ITSS": 17, "PM-IB": 20, "IVT-ITSS": 19, "IVT-IB": 22, "ITSS-IB": 17},
    "02.08": {"PM-IVT": 190, "PM-ITSS": 190, "PM-IB": 150, "IVT-ITSS": 190, "IVT-IB": 140, "ITSS-IB": 120},
    "03.08": {"PM-IVT": 760, "PM-ITSS": 600, "PM-IB": 410, "IVT-ITSS": 750, "IVT-IB": 460, "ITSS-IB": 500},
    "04.08": {"PM-IVT": 1090, "PM-ITSS": 1110, "PM-IB": 1070, "IVT-ITSS": 1050, "IVT-IB": 1040, "ITSS-IB": 1090},
}

INTERSECTIONS_3_4 = {
    "01.08": {"PM-IVT-ITSS": 5, "PM-IVT-IB": 5, "IVT-ITSS-IB": 5, "PM-ITSS-IB": 5, "PM-IVT-ITSS-IB": 3},
    "02.08": {"PM-IVT-ITSS": 70, "PM-IVT-IB": 70, "IVT-ITSS-IB": 70, "PM-ITSS-IB": 70, "PM-IVT-ITSS-IB": 50},
    "03.08": {"PM-IVT-ITSS": 500, "PM-IVT-IB": 260, "IVT-ITSS-IB": 300, "PM-ITSS-IB": 250, "PM-IVT-ITSS-IB": 200},
    "04.08": {"PM-IVT-ITSS": 1020, "PM-IVT-IB": 1020, "IVT-ITSS-IB": 1000, "PM-ITSS-IB": 1040, "PM-IVT-ITSS-IB": 1000},
}


def get_intersection_counts(day):
    q = INTERSECTIONS_3_4[day]["PM-IVT-ITSS-IB"]

    t_pm_ivt_itss = INTERSECTIONS_3_4[day]["PM-IVT-ITSS"] - q
    t_pm_ivt_ib = INTERSECTIONS_3_4[day]["PM-IVT-IB"] - q
    t_ivt_itss_ib = INTERSECTIONS_3_4[day]["IVT-ITSS-IB"] - q
    t_pm_itss_ib = INTERSECTIONS_3_4[day]["PM-ITSS-IB"] - q

    p_pm_ivt = INTERSECTIONS_2[day]["PM-IVT"] - (t_pm_ivt_itss + t_pm_ivt_ib + q)
    p_pm_itss = INTERSECTIONS_2[day]["PM-ITSS"] - (t_pm_ivt_itss + t_pm_itss_ib + q)
    p_pm_ib = INTERSECTIONS_2[day]["PM-IB"] - (t_pm_ivt_ib + t_pm_itss_ib + q)
    p_ivt_itss = INTERSECTIONS_2[day]["IVT-ITSS"] - (t_pm_ivt_itss + t_ivt_itss_ib + q)
    p_ivt_ib = INTERSECTIONS_2[day]["IVT-IB"] - (t_pm_ivt_ib + t_ivt_itss_ib + q)
    p_itss_ib = INTERSECTIONS_2[day]["ITSS-IB"] - (t_pm_itss_ib + t_ivt_itss_ib + q)

    only_pm = TOTAL_COUNTS[day]["PM"] - (p_pm_ivt + p_pm_itss + p_pm_ib + t_pm_ivt_itss + t_pm_ivt_ib + t_pm_itss_ib + q)
    only_ivt = TOTAL_COUNTS[day]["IVT"] - (p_pm_ivt + p_ivt_itss + p_ivt_ib + t_pm_ivt_itss + t_pm_ivt_ib + t_ivt_itss_ib + q)
    only_itss = TOTAL_COUNTS[day]["ITSS"] - (p_pm_itss + p_ivt_itss + p_itss_ib + t_pm_ivt_itss + t_pm_itss_ib + t_ivt_itss_ib + q)
    only_ib = TOTAL_COUNTS[day]["IB"] - (p_pm_ib + p_ivt_ib + p_itss_ib + t_pm_ivt_ib + t_pm_itss_ib + t_ivt_itss_ib + q)

    counts = {
        ("PM",): only_pm, ("IVT",): only_ivt, ("ITSS",): only_itss, ("IB",): only_ib,
        ("PM", "IVT"): p_pm_ivt, ("PM", "ITSS"): p_pm_itss, ("PM", "IB"): p_pm_ib,
        ("IVT", "ITSS"): p_ivt_itss, ("IVT", "IB"): p_ivt_ib, ("ITSS", "IB"): p_itss_ib,
        ("PM", "IVT", "ITSS"): t_pm_ivt_itss, ("PM", "IVT", "IB"): t_pm_ivt_ib,
        ("IVT", "ITSS", "IB"): t_ivt_itss_ib, ("PM", "ITSS", "IB"): t_pm_itss_ib,
        ("PM", "IVT", "ITSS", "IB"): q
    }
    return {k: max(0, int(v)) for k, v in counts.items()}


def generate_applicant_data(id_val, programs_tuple):
    physics = random.randint(60, 100)
    russian = random.randint(60, 100)
    math = random.randint(60, 100)
    achievements = random.randint(0, 10)
    total = physics + russian + math + achievements
    consent = random.choice([True, False])

    priorities = list(range(1, len(programs_tuple) + 1))
    random.shuffle(priorities)

    return {
        "ID": id_val,
        "Consent": consent,
        "Physics": physics,
        "Russian": russian,
        "Math": math,
        "Achievement": achievements,
        "Total": total,
        "Programs": {prog: priorities[i] for i, prog in enumerate(programs_tuple)}
    }


def update_applicant_scores(applicant):
    applicant["Physics"] = random.randint(60, 100)
    applicant["Russian"] = random.randint(60, 100)
    applicant["Math"] = random.randint(60, 100)
    applicant["Achievement"] = random.randint(0, 10)
    applicant["Total"] = (applicant["Physics"] + applicant["Russian"] +
                          applicant["Math"] + applicant["Achievement"])
    applicant["Consent"] = random.choice([True, False])
    return applicant


def main():
    os.makedirs("data", exist_ok=True)

    all_applicants = {}
    next_id = 1000

    for day_idx, day in enumerate(DAYS):
        random.seed(42 + day_idx * 100)
        print(f"\n=== Processing {day} ===")
        target_counts = get_intersection_counts(day)

        if day_idx == 0:
            for prog_tuple, count in target_counts.items():
                for _ in range(count):
                    all_applicants[next_id] = generate_applicant_data(next_id, prog_tuple)
                    next_id += 1
            print(f"Generated {len(all_applicants)} new applicants for {day}")
        else:
            prev_count = len(all_applicants)
            prev_ids = list(all_applicants.keys())

            remove_pct = random.uniform(0.05, 0.10)
            remove_count = int(prev_count * remove_pct)
            ids_to_remove = random.sample(prev_ids, remove_count)
            for id_val in ids_to_remove:
                del all_applicants[id_val]

            remaining_ids = list(all_applicants.keys())
            print(f"Removed {remove_count} ({remove_pct*100:.1f}%) applicants")

            for id_val in remaining_ids:
                update_applicant_scores(all_applicants[id_val])
            print(f"Updated {len(remaining_ids)} applicants")

            remaining_by_group = {}
            for id_val in remaining_ids:
                prog_tuple = tuple(sorted(all_applicants[id_val]["Programs"].keys()))
                if prog_tuple not in remaining_by_group:
                    remaining_by_group[prog_tuple] = []
                remaining_by_group[prog_tuple].append(id_val)

            used_ids = set()
            new_applicants_by_group = {k: [] for k in target_counts.keys()}

            for target_tuple, target_count in target_counts.items():
                sorted_target = tuple(sorted(target_tuple))

                if sorted_target in remaining_by_group:
                    available = [id_val for id_val in remaining_by_group[sorted_target] if id_val not in used_ids]
                    take_count = min(len(available), target_count)
                    for id_val in available[:take_count]:
                        used_ids.add(id_val)
                        new_applicants_by_group[target_tuple].append(id_val)

            for target_tuple, target_count in target_counts.items():
                current_count = len(new_applicants_by_group[target_tuple])
                needed = target_count - current_count

                if needed > 0:
                    unused_remaining = [id_val for id_val in remaining_ids if id_val not in used_ids]
                    reassign_count = min(len(unused_remaining), needed)

                    for id_val in unused_remaining[:reassign_count]:
                        priorities = list(range(1, len(target_tuple) + 1))
                        random.shuffle(priorities)
                        all_applicants[id_val]["Programs"] = {prog: priorities[i] for i, prog in enumerate(target_tuple)}
                        used_ids.add(id_val)
                        new_applicants_by_group[target_tuple].append(id_val)
                        needed -= 1

                    for _ in range(needed):
                        all_applicants[next_id] = generate_applicant_data(next_id, target_tuple)
                        new_applicants_by_group[target_tuple].append(next_id)
                        next_id += 1

            unused_ids = set(remaining_ids) - used_ids
            for id_val in unused_ids:
                del all_applicants[id_val]

            new_count = len(all_applicants)
            kept_from_prev = len(used_ids)
            newly_created = new_count - kept_from_prev

            print(f"Kept {kept_from_prev} from previous day")
            print(f"Created {newly_created} new applicants ({newly_created/new_count*100:.1f}%)")
            print(f"Total: {new_count} unique applicants")

        if day == "01.08":
            for prog in PROGRAMS:
                prog_apps = [a for a in all_applicants.values() if prog in a["Programs"]]
                consent_count = sum(1 for a in prog_apps if a["Consent"])
                if consent_count >= SEATS[prog]:
                    excess = consent_count - SEATS[prog] + random.randint(5, 10)
                    with_consent = [a for a in prog_apps if a["Consent"]]
                    for a in random.sample(with_consent, min(len(with_consent), excess)):
                        a["Consent"] = False

        elif day == "03.08":
            random.seed(300)

            for prog in ["ITSS", "IB"]:
                prog_apps = [a for a in all_applicants.values() if prog in a["Programs"]]
                for a in prog_apps:
                    if a["Consent"]:
                        a["Physics"] = max(60, a["Physics"] - random.randint(25, 40))
                        a["Math"] = max(60, a["Math"] - random.randint(20, 35))
                        a["Russian"] = max(60, a["Russian"] - random.randint(15, 25))
                        a["Total"] = a["Physics"] + a["Russian"] + a["Math"] + a["Achievement"]

            for prog in ["PM", "IVT"]:
                prog_apps = [a for a in all_applicants.values() if prog in a["Programs"]]
                for a in prog_apps:
                    if a["Consent"]:
                        a["Physics"] = min(100, a["Physics"] + random.randint(5, 15))
                        a["Math"] = min(100, a["Math"] + random.randint(5, 15))
                        a["Total"] = a["Physics"] + a["Russian"] + a["Math"] + a["Achievement"]

        elif day == "04.08":
            random.seed(400)

            processed_ids = set()

            boost_config = [
                ("PM", 1.25, 60, True),
                ("IB", 1.17, 40, True),
                ("IVT", 1.24, 70, True),
                ("ITSS", 0.76, 50, False)
            ]

            for prog, boost, count, boost_russian in boost_config:
                prog_apps = [(aid, a) for aid, a in all_applicants.items()
                             if prog in a["Programs"] and a["Consent"] and aid not in processed_ids]
                prog_apps.sort(key=lambda x: x[1]["Total"], reverse=True)

                for aid, a in prog_apps[:count]:
                    a["Physics"] = min(100, int(a["Physics"] * boost))
                    a["Math"] = min(100, int(a["Math"] * boost))
                    if boost_russian:
                        a["Russian"] = min(100, int(a["Russian"] * boost))
                    a["Total"] = a["Physics"] + a["Russian"] + a["Math"] + a["Achievement"]
                    a["Programs"][prog] = 1
                    other_progs = [p for p in a["Programs"].keys() if p != prog]
                    for j, p in enumerate(sorted(other_progs), start=2):
                        a["Programs"][p] = j
                    processed_ids.add(aid)

        for prog in PROGRAMS:
            rows = []
            for id_val, data in all_applicants.items():
                if prog in data["Programs"]:
                    rows.append({
                        "ID": data["ID"],
                        "Consent": data["Consent"],
                        "Priority": data["Programs"][prog],
                        "Physics": data["Physics"],
                        "Russian": data["Russian"],
                        "Math": data["Math"],
                        "Achievement": data["Achievement"],
                        "Total": data["Total"]
                    })
            df = pd.DataFrame(rows)
            df.to_csv(f"data/{day}_{prog}.csv", index=False)
            print(f"  {day}_{prog}.csv: {len(df)} entries")


if __name__ == "__main__":
    main()
