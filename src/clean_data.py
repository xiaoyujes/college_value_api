"""
Clean data/processed/schools.csv into a cleaned version under data/processed/schools_clean.csv.

Run from repo root: python src/clean_data.py
"""
import pandas as pd

INPUT_PATH = "data/processed/schools.csv"
OUTPUT_PATH = "data/processed/schools_clean.csv"
MIN_SIZE = 0 # drop schools with fewer students (adjusted during modeling)

TARGET_RAW = "latest.earnings.10_yrs_after_entry.median" # raw target col name

# renaming columns
RENAME = {
    "id": "school_id",
    "school.name": "name",
    "school.state": "state",
    "school.ownership": "ownership",
    "school.region_id": "region_id",
    "school.locale": "locale",
    "school.carnegie_basic": "carnegie_basic",
    "latest.student.size": "enrollment",
    "latest.admissions.admission_rate.overall": "admission_rate",
    "latest.admissions.sat_scores.average.overall": "sat_avg",
    "latest.cost.tuition.in_state": "tuition_in_state",
    "latest.cost.tuition.out_of_state": "tuition_out_of_state",
    "latest.cost.avg_net_price.public": "net_price_public",
    "latest.cost.avg_net_price.private": "net_price_private",
    "latest.aid.pell_grant_rate": "pell_rate",
    "latest.aid.federal_loan_rate": "loan_rate",
    "latest.school.instructional_expenditure_per_fte": "instr_spend_per_fte",
    "latest.school.faculty_salary": "faculty_salary",
    "latest.school.ft_faculty_rate": "ft_faculty_rate",
    TARGET_RAW: "earnings_10yr_median",
}

PROGRAM_PREFIX = "latest.academics.program_percentage." # degree-share columns

df = pd.read_csv(INPUT_PATH)
n_start = len(df) # keeps track of starting row count
print(f"start: {n_start} rows, {df.shape[1]} columns")

# renaming program-share columns (eg. ...program_percentage.engineering becomes pct_engineering)
program_cols = [c for c in df.columns if c.startswith(PROGRAM_PREFIX)]
rename = dict(RENAME)
rename.update({c: "pct_" + c[len(PROGRAM_PREFIX):] for c in program_cols})
df = df.rename(columns=rename)
print(f"program-share columns found: {len(program_cols)}") # check

# drop schools that have no earning value
df = df.dropna(subset=["earnings_10yr_median"])
print(f"after dropping missing earnings: {len(df)} rows, {n_start - len(df)} dropped")

# combine two net-price columns into one, public price for public schools else, private price
df["net_price"] = df["net_price_public"].where(df["ownership"] == 1, df["net_price_private"])
df = df.drop(columns=["net_price_public", "net_price_private"]) # dropping original after combining

# add missing value flags
df["sat_missing"] = df["sat_avg"].isna().astype(int) # 1 if SAT is blank
df["admission_rate_missing"] = df["admission_rate"].isna().astype(int) # 1 if admission rate is blank

# size filter (used for modeling)
if MIN_SIZE > 0:
    before = len(df)
    df = df[df["enrollment"] >= MIN_SIZE]  # rows that don't have enrollment are dropped
    print(f"after size filter (>= {MIN_SIZE}): {len(df)} rows ({before - len(df)} dropped)")

# dropping bachelor's-predominant column (all schools are bachelor's predominant so it carries no value)
df = df.drop(columns=["school.degrees_awarded.predominant"], errors="ignore")

df.to_csv(OUTPUT_PATH, index=False)  # saving the cleaned table

print("\n=== MISSING VALUES AFTER CLEANING ===")
miss = df.isna().sum()
miss = miss[miss > 0].sort_values(ascending=False)  # only columns that still have blanks
print(pd.DataFrame({"missing": miss, "percent": (miss / len(df) * 100).round(1)}).to_string())
print(f"\nSaved {len(df)} rows, {df.shape[1]} columns to {OUTPUT_PATH}")