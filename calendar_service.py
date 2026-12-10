
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request

SCOPES = [
    "https://www.googleapis.com/auth/calendar.events.readonly"
]

TIMEZONE = ZoneInfo("America/Detroit")

BASE_DIR = Path(__file__).resolve().parent
CREDENTIALS_FILE = BASE_DIR / "credentials.json"
TOKEN_FILE = BASE_DIR / "token.json"


def connect_calendar():

    creds = None

    if TOKEN_FILE.exists():
        creds = Credentials.from_authorized_user_file(
            str(TOKEN_FILE), SCOPES
        )

    if not creds or not creds.valid:

        if creds and creds.expired and creds.refresh_token:
            try:
                creds.refresh(Request())
            except Exception:
                creds = None

        if not creds or not creds.valid:
            flow = InstalledAppFlow.from_client_secrets_file(
                str(CREDENTIALS_FILE), SCOPES
            )

            creds = flow.run_local_server(port=0)

        TOKEN_FILE.write_text(creds.to_json())

    return build(
        "calendar", "v3", credentials=creds
    )


def get_calendar_events(service, work_start, work_end):

    events = []
    page_token = None

    while True:

        result = service.events().list(
            calendarId="primary",
            timeMin=work_start.isoformat(),
            timeMax=work_end.isoformat(),
            singleEvents=True,
            orderBy="startTime",
            pageToken=page_token
        ).execute()

        events.extend(result.get("items", []))

        page_token = result.get("nextPageToken")

        if not page_token:
            break

    return events
