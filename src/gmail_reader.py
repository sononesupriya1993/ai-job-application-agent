from pathlib import Path

from google.auth.exceptions import RefreshError
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

# Read-only: the script can look at emails but never change them
SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]

# Project root folder (job-agent/), so paths work from anywhere
BASE_DIR = Path(__file__).resolve().parent.parent
CREDENTIALS_FILE = BASE_DIR / "credentials.json"
TOKEN_FILE = BASE_DIR / "token.json"


def get_gmail_service():
    """Log in to Gmail and return a connection we can send requests through."""
    creds = None

    # 1. Reuse the saved pass from an earlier login, if there is one
    if TOKEN_FILE.exists():
        creds = Credentials.from_authorized_user_file(str(TOKEN_FILE), SCOPES)

    # 2. If the pass is missing or expired, refresh it or log in again
    if not creds or not creds.valid:
        refreshed = False
        if creds and creds.expired and creds.refresh_token:
            try:
                creds.refresh(Request())
                refreshed = True
            except RefreshError:
                print("Saved login expired. A browser window will open to sign in again.")

        if not refreshed:
            flow = InstalledAppFlow.from_client_secrets_file(
                str(CREDENTIALS_FILE), SCOPES
            )
            creds = flow.run_local_server(port=0)  # opens your browser

        # 3. Save the pass for next time
        TOKEN_FILE.write_text(creds.to_json())

    return build("gmail", "v1", credentials=creds)


def list_recent_subjects(n=5):
    """Return the subject lines of your last n emails (our checkpoint test)."""
    service = get_gmail_service()
    response = service.users().messages().list(userId="me", maxResults=n).execute()

    subjects = []
    for item in response.get("messages", []):
        msg = (
            service.users()
            .messages()
            .get(userId="me", id=item["id"], format="metadata", metadataHeaders=["Subject"])
            .execute()
        )
        headers = msg["payload"]["headers"]
        subject = next((h["value"] for h in headers if h["name"] == "Subject"), "(no subject)")
        subjects.append(subject)
    return subjects