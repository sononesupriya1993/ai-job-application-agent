import time

from src import tracker
from src.cv_reader import load_cv_texts
from src.description_fetcher import fetch_description
from src.scorer import score_full, score_title_only

wb = tracker.load_tracker()
ws = wb["Jobs"]
cv_texts = load_cv_texts()
cv_labels = list(cv_texts.keys())
col = {name: i for i, name in enumerate(tracker.COLUMNS)}

scored, errors, skipped = 0, 0, 0

for row in ws.iter_rows(min_row=2, values_only=False):
    if row[col["Fit score"]].value or row[col["Relevance"]].value:
        skipped += 1
        continue  # already scored on an earlier run

    job = {
        "title": row[col["Job title"]].value,
        "company": row[col["Company"]].value,
        "location": row[col["Location"]].value,
        "link": row[col["Job link"]].value,
    }
    quality = row[col["Description"]].value
    job_key = row[col["Job key"]].value

    if quality == "Full":
        text, _reason = fetch_description(job["link"])
        job["description"] = text or ""
        result = score_full(job, cv_texts)
        updates = {
            "Fit score": result.get("fit_score", ""),
            "Why": result.get("why", ""),
            "CV used": result.get("best_cv", ""),
        }
    else:
        result = score_title_only(job, cv_labels)
        updates = {
            "Relevance": result.get("relevance", ""),
            "Why": result.get("why", ""),
            "CV used": result.get("best_cv", ""),
        }

    if "error" in result:
        errors += 1
        print(f"ERROR  {job['company']} - {job['title']}: {result.get('raw', '')[:100]}")
        continue

    tracker.update_job(wb, job_key, updates)
    scored += 1
    print(f"OK     {job['company']:25} {job['title'][:40]:40} -> {updates}")
    time.sleep(1)  # be polite to Finn's server when re-fetching descriptions

tracker.save(wb)
print(f"\n{scored} scored, {errors} errors, {skipped} already done.")