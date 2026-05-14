import os
import json
from datetime import datetime, timedelta, timezone
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build

SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/spreadsheets",
]


def get_credentials():
    creds = None

    token_json = os.environ.get("GOOGLE_TOKEN_JSON")
    if token_json:
        creds = Credentials.from_authorized_user_info(json.loads(token_json), SCOPES)
    elif os.path.exists("config/token.json"):
        creds = Credentials.from_authorized_user_file("config/token.json", SCOPES)

    if not creds:
        raise RuntimeError(
            "No Google credentials found. Run scripts/generate_token.py locally first."
        )

    if creds.expired and creds.refresh_token:
        creds.refresh(Request())
        if not token_json:
            with open("config/token.json", "w") as f:
                f.write(creds.to_json())

    return creds


def fetch_recent_emails(days=3):
    creds = get_credentials()
    service = build("gmail", "v1", credentials=creds)

    after = (datetime.now(timezone.utc) - timedelta(days=days)).strftime("%Y/%m/%d")
    results = (
        service.users()
        .messages()
        .list(userId="me", q=f"after:{after}", maxResults=100)
        .execute()
    )

    messages = results.get("messages", [])
    emails = []
    for msg in messages:
        full = (
            service.users()
            .messages()
            .get(userId="me", id=msg["id"], format="full")
            .execute()
        )
        parsed = _parse_message(full)
        if parsed:
            emails.append(parsed)

    return emails


def _parse_message(message):
    headers = {h["name"]: h["value"] for h in message["payload"]["headers"]}

    from_header = headers.get("From", "")
    sender_name, sender_email = "", ""
    if "<" in from_header:
        sender_name = from_header.split("<")[0].strip().strip('"')
        sender_email = from_header.split("<")[1].rstrip(">").strip()
    else:
        sender_email = from_header.strip()

    internal_ms = int(message.get("internalDate", 0))
    date_obj = datetime.fromtimestamp(internal_ms / 1000, tz=timezone.utc)

    return {
        "id": message["id"],
        "sender_name": sender_name,
        "sender_email": sender_email,
        "subject": headers.get("Subject", ""),
        "snippet": message.get("snippet", ""),
        "date": date_obj,
    }
