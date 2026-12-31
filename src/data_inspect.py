"""
Data quality check of data pulled from College Scorecard (data/processed/schools.csv).

Run from the repo root: python src/data_inspect.py
"""
import pandas as pd

PATH = "data/processed/schools.csv" # file written by the pull script
TARGET = "latest.earnings.10_yrs_after_entry.median" # prediction value

df = pd.read_csv(PATH) # load CSV into DataFrame

print("=== SHAPE ===")
print(f"{df.shape[0]} rows, {df.shape[1]} columns") # number of schools and columns in our pulled data
print(f"duplicate school ids: {df['id'].duplicated().sum()}") # check for duplicate schools (should be 0)

print("\n=== MISSING VALUES === ")
missing = df.isna().sum().to_frame("missing") # count of missing values per column
missing["percent"] = (missing["missing"] / len(df) * 100).round(1) # convert to percentage
print(missing.sort_values("missing", ascending=False).to_string()) # order so the worst column is first

has_target = df[TARGET].notna() # true for schools that have earning values

print("\n=== TARGET ===")
print(f"schools with earnings: {has_target.sum()} of {len(df)}") # usable training rows
print(df[TARGET].describe().round(0).to_string()) # min, max, median, quartiles

print("\n=== SCHOOLS WITH EARNINGS BY OWNERSHIP (1 public, 2 private nonprofit, 3 for-profit) ===")
# count and typical earnings per type
print(df.groupby("school.ownership")[TARGET].agg(["count", "median"]).round(0).to_string())

print("\n=== SMALL SCHOOLS ===")
size = df["latest.student.size"]
print(f"under 500 students: {(size < 500).sum()}, size missing: {size.isna().sum()}") # candidates for filtering

print("\n=== CORRELATION WITH TARGET ===")
numeric = df.select_dtypes("number").drop(columns=["id"]) # select numerical columns, skipping id
corr = numeric.corr(method="spearman")[TARGET].drop(TARGET) # rank correlation used to handle skewed data
print(corr.sort_values(key=abs, ascending=False).round(2).to_string()) # strongest relationship first