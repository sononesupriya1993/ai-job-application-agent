from src import tracker
from src.cv_reader import load_cv_texts
from src.scorer import score_full

wb = tracker.load_tracker()
ws = wb["Jobs"]
col = {name: i for i, name in enumerate(tracker.COLUMNS)}
cv_texts = load_cv_texts()

# Show every title-only job so you can pick one by number
candidates = []
for row in ws.iter_rows(min_row=2, values_only=False):
    if row[col["Description"]].value in ("Title only", None) or "Unclear" in str(row[col["Relevance"]].value):
        candidates.append(row)

if not candidates:
    print("No title-only jobs found.")
    raise SystemExit

print("Which job do you want to paste a description for?\n")
for i, row in enumerate(candidates):
    print(f"[{i}] {row[col['Company']].value} — {row[col['Job title']].value} (current: {row[col['Relevance']].value})")

choice = int(input("\nEnter the number: "))
job_row = candidates[choice]

print("\nPaste the full job description below.")
print("When you're done, type END on its own line and press Enter.\n")
lines = []
while True:
    line = input()
    if line.strip() == "END":
        break
    lines.append(line)
description = "\n".join(lines)

job = {
    "title": job_row[col["Job title"]].value,
    "company": job_row[col["Company"]].value,
    "location": job_row[col["Location"]].value,
    "description": description,
}

result = score_full(job, cv_texts)
if "error" in result:
    print("Could not parse the model's response:", result.get("raw", "")[:300])
    raise SystemExit

updates = {
    "Fit score": result.get("fit_score", ""),
    "Relevance": None,  # clear the old guess now that we have a real score
    "Why": result.get("why", ""),
    "CV used": result.get("best_cv", ""),
    "Description": "Full (manual)",
}
tracker.update_job(wb, job_row[col["Job key"]].value, updates)
tracker.save(wb)

print(f"\nUpdated: {job['company']} — {job['title']}")
print(updates)