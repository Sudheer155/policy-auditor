
from pathlib import Path

import pandas as pd

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

METRO_CITIES = {"Mumbai", "Delhi", "Bengaluru", "Chennai"}


# ---------------------------------------------------------------- one function per rule
# Each function takes ONE row and returns the violated clause (a string) or None.

def check_hotel_limit(row):
    if row["category"] != "hotel":
        return None
    if row["city"] in METRO_CITIES:
        return "4.2" if row["amount"] > 8000 else None
    return "4.1" if row["amount"] > 5000 else None


def check_meals_limit(row):
    if row["category"] == "meals" and row["amount"] > 1500:
        return "5.1"
    return None


def check_local_travel_limit(row):
    if row["category"] == "local_travel" and row["amount"] > 2000:
        return "6.1"
    return None


def check_manager_approval(row):
    if row["category"] == "equipment" and row["amount"] > 10000 and row["manager_approved"] != "yes":
        return "7.1"
    return None


def check_director_approval(row):
    if row["amount"] > 25000 and row["director_approved"] != "yes":
        return "7.2"
    return None


def check_late_submission(row):
    days = (pd.to_datetime(row["submission_date"]) - pd.to_datetime(row["expense_date"])).days
    return "8.1" if days > 30 else None


def check_weekend_justification(row):
    is_weekend = pd.to_datetime(row["expense_date"]).dayofweek >= 5  # 5=Sat, 6=Sun
    no_reason = str(row["description"]).strip() == ""
    return "9.2" if (is_weekend and no_reason) else None


ROW_CHECKS = [
    check_hotel_limit,
    check_meals_limit,
    check_local_travel_limit,
    check_manager_approval,
    check_director_approval,
    check_late_submission,
    check_weekend_justification,
]


# ---------------------------------------------------------------- checks that need the whole table

def find_duplicates(df):
    """Same employee + category + amount + date = duplicate.
    We sort by claim_id and keep the FIRST one, so only the later copies are flagged."""
    df = df.sort_values("claim_id")
    dup_mask = df.duplicated(subset=["employee_id", "category", "amount", "expense_date"], keep="first")
    return df.loc[dup_mask, "claim_id"].tolist()


def detect_outliers(df):
    """IQR outliers per category. These are WARNINGS for analysis, not policy violations,
    so they are reported separately and not compared with the answer sheet."""
    flagged = []
    for _, group in df.groupby("category"):
        q1, q3 = group["amount"].quantile(0.25), group["amount"].quantile(0.75)
        iqr = q3 - q1
        low, high = q1 - 1.5 * iqr, q3 + 1.5 * iqr
        flagged += group.loc[(group["amount"] < low) | (group["amount"] > high), "claim_id"].tolist()
    return flagged


# ---------------------------------------------------------------- run everything

def run_all_checks(df):
    df = df.copy()
    df["description"] = df["description"].fillna("")
    results = []

    for _, row in df.iterrows():
        for check in ROW_CHECKS:
            clause = check(row)
            if clause:
                results.append({"claim_id": row["claim_id"], "violated_clause": clause})

    for claim_id in find_duplicates(df):
        results.append({"claim_id": claim_id, "violated_clause": "8.2"})

    return pd.DataFrame(results, columns=["claim_id", "violated_clause"])


def evaluate(predicted, answer_sheet):
    """Compare (claim_id, clause) pairs with the answer sheet."""
    pred = set(zip(predicted["claim_id"], predicted["violated_clause"]))
    actual = set(zip(answer_sheet["claim_id"], answer_sheet["violated_clause"]))

    caught = pred & actual
    missed = actual - pred
    false_alarms = pred - actual

    precision = len(caught) / len(pred) if pred else 0
    recall = len(caught) / len(actual) if actual else 0
    f1 = 2 * precision * recall / (precision + recall) if (precision + recall) else 0

    print(f"Planted violations : {len(actual)}")
    print(f"Caught             : {len(caught)}")
    print(f"Missed             : {len(missed)}  {sorted(missed)}")
    print(f"False alarms       : {len(false_alarms)}  {sorted(false_alarms)}")
    print(f"Precision {precision:.3f} | Recall {recall:.3f} | F1 {f1:.3f}")


if __name__ == "__main__":
    expenses = pd.read_csv(DATA_DIR / "expenses.csv")
    # clause numbers like "4.2" must be read as TEXT, not decimals
    answers = pd.read_csv(DATA_DIR / "answer_sheet.csv", dtype={"violated_clause": str})

    flagged = run_all_checks(expenses)
    flagged.to_csv(DATA_DIR / "checker_output.csv", index=False)

    evaluate(flagged, answers)
    print(f"IQR outlier warnings (not violations): {len(detect_outliers(expenses))}")
