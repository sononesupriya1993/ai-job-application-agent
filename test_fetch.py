import time
from pathlib import Path

from src.job_parser import load_eml, parse_email
from src.description_fetcher import fetch_description

jobs = []
for path in sorted(Path("samples").glob("*.eml")):
    jobs.extend(parse_email(load_eml(path)))

# Only test jobs that actually have a link (some Finn/Indeed entries won't)
jobs = [j for j in jobs if j.get("link")]

# Test a handful from each platform instead of just the first 10 overall
by_platform = {}
for j in jobs:
    by_platform.setdefault(j["platform"], []).append(j)

jobs = by_platform.get("Finn", [])[:4] + by_platform.get("Indeed", [])[:2] + by_platform.get("LinkedIn", [])[:1]
results = {"ok": 0, "failed": 0}
for job in jobs[:10]:  # a small batch first, so we don't hammer any site
    text, reason = fetch_description(job["link"])
    if text:
        results["ok"] += 1
        print(f"OK    {job['platform']:8} {job['company']:25} {len(text)} chars")
    else:
        results["failed"] += 1
        print(f"FAIL  {job['platform']:8} {job['company']:25} reason: {reason}")
    time.sleep(2)  # be polite between requests

print(f"\n{results['ok']} succeeded, {results['failed']} failed, out of {len(jobs[:10])}")