from pathlib import Path
from src.job_parser import load_eml, parse_email

total = 0
for path in sorted(Path("samples").glob("*.eml")):
    jobs = parse_email(load_eml(path))
    total += len(jobs)
    print(f"\n{path.name[:50]} -> {len(jobs)} job(s)")
    for j in jobs:
        print(f"   {j['platform']} | {j['title']} | {j['company']} | {j['location']}")
print(f"\nTotal: {total} jobs")