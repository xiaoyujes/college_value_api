"""
Pulling bachelor's-granting US colleges from the CollegeScore API

Reads API_KEY_COLLEGE_SCORECARD from .env file and downloads every page of
results (cached on disk), and writes one flat table to
data/processed/schools.csv.

Run from the repo root: python src/pull_data.py
"""
import csv
import json
import math
import os
import time
from pathlib import Path
import requests
from dotenv import load_dotenv

load_dotenv() # read .env variable into environment variable

BASE_URL = "https://api.data.gov/ed/collegescorecard/v1/schools"
PER_PAGE = 100 # max API size
DELAY = 0.5 # seconds between requests
MAX_RETRIES = 3 # number of times to retry

RAW_DIR = Path("data/raw") # cached API responses
OUTPUT_PATH = Path("data/processed/schools.csv") # final table

# only bachelor's predominant schools for comparability
FILTERS = {"school.degrees_awarded.predominant": 3}

FIELDS = [
    # school identifiers
    "id",
    "school.name",
    "school.state",
    # categorical features
    "school.ownership",
    "school.degrees_awarded.predominant",
    "school.region_id",
    "school.locale",
    "school.carnegie_basic",
    # numeric features
    "latest.student.size",
    "latest.admissions.admission_rate.overall",
    "latest.admissions.sat_scores.average.overall",
    "latest.cost.tuition.in_state",
    "latest.cost.tuition.out_of_state",
    "latest.cost.avg_net_price.public",
    "latest.cost.avg_net_price.private",
    "latest.aid.pell_grant_rate",
    "latest.aid.federal_loan_rate",
    "latest.school.instructional_expenditure_per_fte",
    "latest.school.faculty_salary",
    "latest.school.ft_faculty_rate",
    # degree share by field
    "latest.academics.program_percentage.engineering",
    "latest.academics.program_percentage.computer",
    "latest.academics.program_percentage.business_marketing",
    "latest.academics.program_percentage.health",
    "latest.academics.program_percentage.education",
    "latest.academics.program_percentage.biological",
    "latest.academics.program_percentage.psychology",
    "latest.academics.program_percentage.social_science",
    "latest.academics.program_percentage.visual_performing",
    # target feature
    "latest.earnings.10_yrs_after_entry.median",
]

############FUNCTIONS############
def get_api_key() -> str:
    key = os.environ.get("API_KEY_COLLEGE_SCORECARD")

    if not key:
        raise SystemError("API_KEY_COLLEGE_SCORECARD environment variable not set (add to .env file)")

    return key


def fetch_page(page: int, api_key: str) -> dict:
    """
    Returns one page of results using on-disk cache when possible
    :param page: Page chunk
    :param api_key: API key
    :return: A page of results
    """
    cache_file = RAW_DIR / f"schools_page_{page:03d}.json"

    if cache_file.exists(): # check if already downloaded
        return json.loads(cache_file.read_text(encoding="utf-8"))

    params = {
        "api_key": api_key,
        "fields": ",".join(FIELDS),
        "per_page": PER_PAGE,
        "page": page,
        "sort": "id:asc", # fixed order so there is no overlap
        **FILTERS,
    }

    for attempt in range(1, MAX_RETRIES + 1):
        time.sleep(DELAY)

        try:
            resp = requests.get(BASE_URL, params=params, timeout=30)
        except requests.exceptions.RequestException as e:
            print(f"page {page}: network error ({type(e).__name__}), attempt {attempt}")
            time.sleep(2 * attempt)
            continue

        if resp.status_code == 200:
            data = resp.json()
            cache_file.write_text(json.dumps(data), encoding="utf-8")
            return data

        if resp.status_code == 429:
            print(f"page {page}: rate limited (429), waiting before retry {attempt}")
            time.sleep(30 * attempt)
            continue

        if resp.status_code in (401, 403):
            raise SystemExit(f"API key rejected (HTTP {resp.status_code}). Check .env")

        raise SystemExit(f"Unexpected response on page {page}: HTTP {resp.status_code}")

    raise SystemExit(f"Giving up on page {page} after {MAX_RETRIES} attempts.")


def main() -> None:
    api_key = get_api_key()
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    first = fetch_page(0, api_key)
    total = first["metadata"]["total"]

    n_pages = math.ceil(total / PER_PAGE)
    print(f"{total} schools across {n_pages} pages")

    rows = list(first["results"])
    for page in range(1, n_pages):
        rows.extend(fetch_page(page, api_key)["results"])
        print(f"  fetched page {page + 1} of {n_pages}")

    if len(rows) != total:  # mismatch
        print(f"WARNING: expected {total} rows but collected {len(rows)}")

    with OUTPUT_PATH.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        for row in rows:
            writer.writerow({k: row.get(k) for k in FIELDS})  # change missing keys to blank
    print(f"Saved {len(rows)} rows to {OUTPUT_PATH}")


if __name__ == "__main__":
    main()