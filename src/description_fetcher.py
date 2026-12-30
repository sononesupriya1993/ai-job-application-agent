import requests
from bs4 import BeautifulSoup

# A normal browser-style request; some sites refuse anything that looks like a bot
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9,no;q=0.8",
    "Referer": "https://www.google.com/",
}

LOGIN_WALL_MARKERS = [
    "sign in to view", "logg inn for å se", "join linkedin",
    "create an account to continue", "sign in to see",
]


def fetch_description(url, timeout=15):
    """
    Try to read a job page's visible text.
    Returns (text, None) on success, or (None, reason) if it couldn't be read.
    """
    if "linkedin.com" in url:
        return None, "LinkedIn blocks this; scoring from title/company only"

    if "indeed.com" in url:
        return None, "Indeed blocks this; scoring from title/company only"

    try:
        response = requests.get(url, headers=HEADERS, timeout=timeout, allow_redirects=True)
    except requests.RequestException as e:
        return None, f"request failed: {e}"

    if response.status_code != 200:
        return None, f"http {response.status_code}"

    soup = BeautifulSoup(response.text, "html.parser")
    for tag in soup(["script", "style", "nav", "footer", "header"]):
        tag.decompose()

    text = soup.get_text("\n", strip=True)
    text = "\n".join(line for line in text.splitlines() if line.strip())

    if len(text) < 200:
        return None, "almost no readable text (likely JavaScript-only or blocked)"

    if any(marker in text.lower() for marker in LOGIN_WALL_MARKERS):
        return None, "login wall detected"

    return text[:6000], None