from pathlib import Path

from src import tracker
from src.description_fetcher import fetch_description
from src.job_parser import load_eml, parse_email

wb = tracker.load_tracker()
seen = tracker.get_seen_keys(wb)

added, skipped = 0, 0
for path in sorted(Path("samples").glob("*.eml")):
    for job in parse_email(load_eml(path)):
        if job.get("link"):
            text, reason = fetch_description(job["link"])
            job["description_quality"] = "Full" if text else "Title only"
        else:
            job["description_quality"] = "Title only"

        if tracker.add_job(wb, seen, job):
            added += 1
        else:
            skipped += 1

tracker.save(wb)
print(f"Added {added} new job(s), skipped {skipped} duplicate(s).")
print(f"Saved to {tracker.TRACKER_FILE}")
