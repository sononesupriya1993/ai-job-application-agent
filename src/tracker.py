from datetime import date
from pathlib import Path

from openpyxl import Workbook, load_workbook

BASE_DIR = Path(__file__).resolve().parent.parent
TRACKER_FILE = BASE_DIR / "output" / "job_tracker.xlsx"

COLUMNS = [
    "Date analysed", "Platform", "Company", "Job title", "Location",
    "Job link", "Description", "Fit score", "Relevance", "Why",
    "CV used", "Cover letter file", "Status", "Job key",
]


def _new_workbook():
    wb = Workbook()
    ws = wb.active
    ws.title = "Jobs"
    ws.append(COLUMNS)
    return wb


def load_tracker():
    """Open the tracker file, creating it with headers if it doesn't exist yet."""
    if TRACKER_FILE.exists():
        return load_workbook(TRACKER_FILE)
    TRACKER_FILE.parent.mkdir(parents=True, exist_ok=True)
    wb = _new_workbook()
    wb.save(TRACKER_FILE)
    return wb


def get_seen_keys(wb):
    """Read every job_key already recorded, so we know what's already in the sheet."""
    ws = wb["Jobs"]
    idx = COLUMNS.index("Job key")
    keys = set()
    for row in ws.iter_rows(min_row=2, values_only=True):
        if row[idx]:
            keys.add(row[idx])
    return keys

def update_job(wb, job_key, updates):
    """Fill in specific columns for the row matching job_key. Returns True if found."""
    ws = wb["Jobs"]
    key_idx = COLUMNS.index("Job key")
    for row in ws.iter_rows(min_row=2):
        if row[key_idx].value == job_key:
            for col_name, value in updates.items():
                row[COLUMNS.index(col_name)].value = value
            return True
    return False

def add_job(wb, seen_keys, job):
    """
    Append one job row if it's not already in the sheet.
    `seen_keys` is the set from get_seen_keys(); we update it as we go,
    so duplicates within the same run are also caught.
    Returns True if the row was added, False if it was skipped as a duplicate.
    """
    if job["job_key"] in seen_keys:
        return False

    ws = wb["Jobs"]
    ws.append([
        job.get("date_analysed", date.today().isoformat()),
        job.get("platform", ""),
        job.get("company", ""),
        job.get("title", ""),
        job.get("location", ""),
        job.get("link", ""),
        job.get("description_quality", ""),  # "Full" or "Title only"
        job.get("fit_score", ""),            # number, filled in Phase 5, Full jobs only
        job.get("relevance", ""),            # text, filled in Phase 5, Title-only jobs
        job.get("why", ""),
        job.get("cv_used", ""),
        job.get("cover_letter_file", ""),
        job.get("status", "To review"),
        job["job_key"],
    ])
    seen_keys.add(job["job_key"])
    return True


def save(wb):
    wb.save(TRACKER_FILE)