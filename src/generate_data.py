import random
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

random.seed(42)  # same data every run

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DATA_DIR.mkdir(exist_ok=True)

METRO = ["Mumbai", "Delhi", "Bengaluru", "Chennai"]
NON_METRO = ["Hyderabad", "Guntur", "Pune", "Kolkata", "Vijayawada", "Jaipur"]
CITIES = METRO + NON_METRO
DEPARTMENTS = ["Sales", "Engineering", "HR", "Finance", "Marketing"]
NAMES = ["Ravi", "Priya", "Arjun", "Sneha", "Kiran", "Anil", "Meera", "Vikram", "Divya", "Rahul","Pooja", "Suresh", "Neha", "Manoj", "Lakshmi", "Harish", "Anita", "Sanjay", "Deepa", "Varun",
"Swathi", "Naveen", "Geeta", "Ajay", "Rekha", "Mohan", "Kavya", "Rohit", "Sunita", "Tarun"]
EMPLOYEES = [
    {"employee_id": f"EMP{i+1:03d}", "employee_name": NAMES[i], "department": DEPARTMENTS[i % 5]}
    for i in range(30)
]

DESCRIPTIONS = {
    "hotel": "Hotel stay for client visit",
    "meals": "Meals during business travel",
    "local_travel": "Cab for client meeting",
    "flight": "Economy flight for project work",
    "equipment": "Office equipment purchase",
}


def random_weekday(start=date(2026, 1, 5), end=date(2026, 9, 30)):
    while True:
        d = start + timedelta(days=random.randint(0, (end - start).days))
        if d.weekday() < 5:  # Mon-Fri
            return d


def random_weekend(start=date(2026, 1, 5), end=date(2026, 9, 30)):
    while True:
        d = start + timedelta(days=random.randint(0, (end - start).days))
        if d.weekday() >= 5:  # Sat-Sun
            return d


def make_row(category, amount, city=None, exp_date=None, days_to_submit=None,
             manager="no", director="no", description=None):
    emp = random.choice(EMPLOYEES)
    exp_date = exp_date or random_weekday()
    days_to_submit = days_to_submit if days_to_submit is not None else random.randint(1, 25)
    return {
        "claim_id": None,  # assigned later
        **emp,
        "city": city or random.choice(CITIES),
        "category": category,
        "amount": int(amount),
        "expense_date": exp_date.isoformat(),
        "submission_date": (exp_date + timedelta(days=days_to_submit)).isoformat(),
        "manager_approved": manager,
        "director_approved": director,
        "description": DESCRIPTIONS.get(category, "Miscellaneous expense") if description is None else description,
    }


# ---------------------------------------------------------------- Stage 1: normal rows
def make_normal_row():
    category = random.choice(["hotel", "meals", "local_travel", "flight", "equipment"])
    city = random.choice(CITIES)
    manager, director = "no", "no"
    if category == "hotel":
        limit = 8000 if city in METRO else 5000
        amount = random.randint(2000, limit)          # within the limit
    elif category == "meals":
        amount = random.randint(200, 1500)
    elif category == "local_travel":
        amount = random.randint(100, 2000)
    elif category == "flight":
        amount = random.randint(3000, 20000)          # stays below 25,000
    else:  # equipment
        amount = random.randint(1000, 24000)
        if amount > 10000:
            manager = "yes"                           # approval given, so it is legal
    return make_row(category, amount, city=city, manager=manager, director=director)


def make_borderline_rows():
    """Rows exactly AT the limit. These are legal, and test your > vs >= logic."""
    return [
        make_row("hotel", 5000, city="Guntur"),
        make_row("hotel", 8000, city="Mumbai"),
        make_row("meals", 1500),
        make_row("local_travel", 2000),
        make_row("equipment", 10000),                              # exactly 10,000: no approval needed
        make_row("flight", 3000, days_to_submit=30),               # exactly 30 days: still on time
    ]


# ---------------------------------------------------------------- Stage 2: planted violations
def plant_violations():
    """Returns a list of (row_dict, violated_clause, violation_type)."""
    planted = []

    for _ in range(10):  # hotel over limit
        city = random.choice(CITIES)
        if city in METRO:
            planted.append((make_row("hotel", random.randint(8001, 12000), city=city), "4.2", "hotel_over_limit"))
        else:
            planted.append((make_row("hotel", random.randint(5001, 9000), city=city), "4.1", "hotel_over_limit"))

    for _ in range(8):  # meals over limit
        planted.append((make_row("meals", random.randint(1501, 3000)), "5.1", "meals_over_limit"))

    for _ in range(4):  # local travel over limit
        planted.append((make_row("local_travel", random.randint(2001, 3500)), "6.1", "local_travel_over_limit"))

    for _ in range(8):  # equipment above 10,000 without manager approval
        planted.append((make_row("equipment", random.randint(10001, 24000), manager="no"), "7.1", "no_manager_approval"))

    for _ in range(5):  # above 25,000 without director approval (manager approved, director not)
        planted.append((make_row("equipment", random.randint(25001, 60000), manager="yes", director="no"),
                        "7.2", "no_director_approval"))

    for _ in range(8):  # late submission (31-60 days)
        planted.append((make_row("meals", random.randint(300, 1500), days_to_submit=random.randint(31, 60)),
                        "8.1", "late_submission"))

    for _ in range(3):  # weekend expense with no justification
        planted.append((make_row("meals", random.randint(300, 1500), exp_date=random_weekend(), description=""),
                        "9.2", "weekend_no_justification"))

    return planted


def main():
    # normal rows
    rows = [make_normal_row() for _ in range(944)] + make_borderline_rows()  # 950 rows

    # planted violations
    planted = plant_violations()
    answer = []

    # assign IDs in order: normal rows first, then violations, then duplicates last.
    # Duplicates get the highest IDs so the checker can keep the first and flag the later copy.
    claim_no = 1
    for r in rows:
        r["claim_id"] = f"E{claim_no:04d}"
        claim_no += 1

    for r, clause, vtype in planted:
        r["claim_id"] = f"E{claim_no:04d}"
        answer.append({"claim_id": r["claim_id"], "violated_clause": clause, "violation_type": vtype})
        rows.append(r)
        claim_no += 1

    # duplicates: copy a normal row, give the copy a NEW claim_id
    normal_rows = rows[:944]
    for src in random.sample(normal_rows, 8):
        copy = dict(src)
        copy["claim_id"] = f"E{claim_no:04d}"
        answer.append({"claim_id": copy["claim_id"], "violated_clause": "8.2", "violation_type": "duplicate"})
        rows.append(copy)
        claim_no += 1

    df = pd.DataFrame(rows).sample(frac=1, random_state=42).reset_index(drop=True)  # shuffle
    df.to_csv(DATA_DIR / "expenses.csv", index=False)
    pd.DataFrame(answer).to_csv(DATA_DIR / "answer_sheet.csv", index=False)

    print(f"Saved {len(df)} expense rows and {len(answer)} planted violations to {DATA_DIR}")


if __name__ == "__main__":
    main()
