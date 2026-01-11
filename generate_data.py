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
    return {k: int(v) for k, v in counts.items()}

def generate_applicant_data(id_val, programs_tuple):
    physics = random.randint(60, 100)
    russian = random.randint(60, 100)
    math = random.randint(60, 100)
    achievements = random.randint(0, 10)
    total = physics + russian + math + achievements
    consent = random.choice([True, False])
    
    # Priority for each program in the tuple
    priorities = list(range(1, len(programs_tuple) + 1))
    random.shuffle(priorities)
    
    applicant = {
        "ID": id_val,
        "Consent": consent,
        "Physics": physics,
        "Russian": russian,
        "Math": math,
        "Achievement": achievements,
        "Total": total,
        "Programs": {}
    }
    for i, prog in enumerate(programs_tuple):
        applicant["Programs"][prog] = priorities[i]
    return applicant

def main():
    os.makedirs("data", exist_ok=True)
    
    current_applicants = {} # ID -> applicant_data
    
    for day_idx, day in enumerate(DAYS):
        target_counts = get_intersection_counts(day)
        
        # Point 10: 5-10% removals, 10%+ new
        if day_idx > 0:
            # Removals
            ids = list(current_applicants.keys())
            original_count = len(ids)
            remove_count = int(original_count * random.uniform(0.05, 0.10))
            for i in range(remove_count):
                del current_applicants[ids[i]]

            # Updates (all remaining get updated)
            for id_val in current_applicants:
                current_applicants[id_val]["Physics"] = random.randint(60, 100)
                current_applicants[id_val]["Russian"] = random.randint(60, 100)
                current_applicants[id_val]["Math"] = random.randint(60, 100)
                current_applicants[id_val]["Achievement"] = random.randint(0, 10)
                current_applicants[id_val]["Total"] = (current_applicants[id_val]["Physics"] +
                                                      current_applicants[id_val]["Russian"] +
                                                      current_applicants[id_val]["Math"] +
                                                      current_applicants[id_val]["Achievement"])
                current_applicants[id_val]["Consent"] = random.choice([True, False])

            # Guaranteed new additions: >10% of original count
            min_new_count = int(original_count * 0.11)  # Гарантируем >10%

        # Current counts in memory
        current_groups = {} # programs_tuple -> [ids]
        for id_val, data in current_applicants.items():
            prog_tuple = tuple(sorted(data["Programs"].keys()))
            if prog_tuple not in current_groups:
                current_groups[prog_tuple] = []
            current_groups[prog_tuple].append(id_val)
            
        # Re-balancing to match target_counts
        new_applicants = {}
        id_counter = 1000 + day_idx * 10000
        
        for prog_tuple, target_count in target_counts.items():
            # Sort prog_tuple to match group keys
            sorted_tuple = tuple(sorted(prog_tuple))
            existing_ids = current_groups.get(sorted_tuple, [])
            
            if len(existing_ids) > target_count:
                # Need to remove some from this group to match count
                keep_ids = existing_ids[:target_count]
                for id_val in existing_ids[target_count:]:
                    if id_val in current_applicants:
                        del current_applicants[id_val]
                current_groups[sorted_tuple] = keep_ids
            elif len(existing_ids) < target_count:
                # Need to add new ones
                needed = target_count - len(existing_ids)
                for _ in range(needed):
                    while id_counter in current_applicants or id_counter in new_applicants:
                        id_counter += 1
                    new_applicants[id_counter] = generate_applicant_data(id_counter, prog_tuple)
                    id_counter += 1
        
        current_applicants.update(new_applicants)

        # Ensure we have at least min_new_count new applicants (requirement 2.10)
        if day_idx > 0:
            actual_new_count = len(new_applicants)
            if actual_new_count < min_new_count:
                additional_needed = min_new_count - actual_new_count
                # Add random applicants from different program combinations
                prog_combinations = list(target_counts.keys())
                for _ in range(additional_needed):
                    while id_counter in current_applicants:
                        id_counter += 1
                    prog_tuple = random.choice(prog_combinations)
                    current_applicants[id_counter] = generate_applicant_data(id_counter, prog_tuple)
                    id_counter += 1

        # Final check for point 11 on 04.08
        if day == "04.08":
            for prog in PROGRAMS:
                prog_apps = [a for a in current_applicants.values() if prog in a["Programs"]]
                consent_count = sum(1 for a in prog_apps if a["Consent"])
                if consent_count <= SEATS[prog]:
                    # Flip some consents to True
                    needed = SEATS[prog] - consent_count + random.randint(5, 15)
                    no_consent = [a for a in prog_apps if not a["Consent"]]
                    for a in random.sample(no_consent, min(len(no_consent), needed)):
                        a["Consent"] = True

        # Export to CSVs
        for prog in PROGRAMS:
            rows = []
            for id_val, data in current_applicants.items():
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
            print(f"Generated data/{day}_{prog}.csv with {len(df)} entries.")

if __name__ == "__main__":
    main()
