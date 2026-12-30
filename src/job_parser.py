import re
from email import policy
from email.parser import BytesParser
from email.utils import parsedate_to_datetime

# Lines that appear in LinkedIn emails but are not part of a job card
LINKEDIN_SKIP_PREFIXES = ("your job alert for", "new jobs match", "jobs similar to")


def load_eml(path):
    """Read a saved .eml file into an email object (used for testing)."""
    with open(path, "rb") as f:
        return BytesParser(policy=policy.default).parse(f)


def _text_body(msg):
    part = msg.get_body(preferencelist=("plain",))
    return part.get_content() if part else ""


def _clean_lines(block):
    """Split text into stripped, non-empty lines, dropping lines that are just links."""
    lines = [ln.strip() for ln in block.splitlines()]
    return [ln for ln in lines if ln and not ln.lower().startswith("http")]


def detect_platform(msg):
    sender = str(msg["From"]).lower()
    if "linkedin.com" in sender:
        return "LinkedIn"
    if "indeed.com" in sender:
        return "Indeed"
    if "finn.no" in sender:
        return "Finn"
    return None


def _email_date(msg):
    try:
        return parsedate_to_datetime(msg["Date"]).date().isoformat()
    except Exception:
        return ""


# ---------- LinkedIn ----------
def parse_linkedin(msg):
    body = _text_body(msg)
    jobs = []
    # Each job card ends with a "View job: <link>" line, so we find those
    for match in re.finditer(r"View job:\s*(https?://\S+)", body):
        job_id = re.search(r"/jobs/view/(\d+)", match.group(1))
        if not job_id:
            continue
        # Text between the previous card's link and this one
        start = body.rfind("View job:", 0, match.start())
        start = body.find("\n", start) if start != -1 else 0
        card = body[start:match.start()]
        # Drop alert header lines, then read: title, company, location
        lines = [ln for ln in _clean_lines(card)
                 if not ln.lower().startswith(LINKEDIN_SKIP_PREFIXES)
                 and not set(ln) <= {"-"}]
        if len(lines) < 2:
            continue
        jobs.append({
            "platform": "LinkedIn",
            "title": lines[0],
            "company": lines[1],
            "location": lines[2] if len(lines) > 2 else "",
            "link": f"https://www.linkedin.com/jobs/view/{job_id.group(1)}/",
            "job_key": f"linkedin:{job_id.group(1)}",
        })
    return jobs


# ---------- Indeed ----------
def parse_indeed(msg):
    body = _text_body(msg)
    match = re.search(r"View job:\s*(https?://\S+)", body)
    if not match:
        return []
    lines = _clean_lines(body[:match.start()])
    if lines and lines[-1].lower().startswith("salary"):
        lines.pop()  # salary in these emails is unreliable, so we ignore it
    if len(lines) < 3:
        return []
    title, company, location = lines[-3], lines[-2], lines[-1]
    return [{
        "platform": "Indeed",
        "title": title,
        "company": company,
        "location": location,
        "link": match.group(1),
        # Indeed links are tracking links, so we identify a job by company + title
        "job_key": f"indeed:{company.lower()}|{title.lower()}",
    }]


# ---------- Finn ----------
FINN_JOB_PATTERN = re.compile(
    r"([^\n]+)\n\n-{5,}\n([^\n]+?)\s*\n\(\s*(https?://\S+?)\s*\)\n-{5,}\n\n([^\n]+)"
)


def parse_finn(msg):
    subject = str(msg["Subject"])

    # "Did you apply?" emails repeat a job we already saw in the original alert, so skip them
    if "søkte du på jobben" in subject.lower():
        return []

    body = _text_body(msg)
    jobs = []
    for company, title, link, _tagline in FINN_JOB_PATTERN.findall(body):
        company, title = company.strip(), title.strip()
        jobs.append({
            "platform": "Finn",
            "title": title,
            "company": company,
            "location": "",  # not given in the alert email; filled in later from the job page
            "link": link,
            # Finn links are tracking redirects, so we identify a job by company + title
            "job_key": f"finn:{company.lower()}|{title.lower()}",
        })
    return jobs


PARSERS = {"LinkedIn": parse_linkedin, "Indeed": parse_indeed, "Finn": parse_finn}


def parse_email(msg):
    """Return a list of job dictionaries found in one email."""
    platform = detect_platform(msg)
    if platform is None:
        return []
    date = _email_date(msg)
    jobs = PARSERS[platform](msg)
    for job in jobs:
        job["email_date"] = date
    return jobs