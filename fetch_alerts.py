"""Download recent job alert emails from Gmail into the samples folder.

After this, run test_tracker.py as before. It reads every .eml file in samples/.
Read-only: this script never changes or deletes anything in Gmail.
"""
import base64
from pathlib import Path

from src.gmail_reader import get_gmail_service

# Which emails to fetch. Change 7d to e.g. 14d to look further back.
QUERY = "from:(jobalerts-noreply@linkedin.com OR finn.no OR indeed.com) newer_than:7d"
MAX_EMAILS = 50

SAMPLES_DIR = Path(__file__).resolve().parent / "samples"


def main():
    service = get_gmail_service()
    response = (
        service.users()
        .messages()
        .list(userId="me", q=QUERY, maxResults=MAX_EMAILS)
        .execute()
    )
    messages = response.get("messages", [])
    print(f"Found {len(messages)} email(s) matching: {QUERY}")

    saved, already = 0, 0
    for item in messages:
        out_file = SAMPLES_DIR / f"gmail_{item['id']}.eml"
        if out_file.exists():
            already += 1
            continue

        msg = (
            service.users()
            .messages()
            .get(userId="me", id=item["id"], format="raw")
            .execute()
        )
        raw_bytes = base64.urlsafe_b64decode(msg["raw"])
        out_file.write_bytes(raw_bytes)
        saved += 1
        print(f"  saved {out_file.name}  ({msg.get('snippet', '')[:60]}...)")

    print(f"Saved {saved} new email(s), {already} were already downloaded.")


if __name__ == "__main__":
    main()
