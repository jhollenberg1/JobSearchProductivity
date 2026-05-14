import os
from googleapiclient.discovery import build
from src.gmail_client import get_credentials

SHEET_ID = os.environ.get("GOOGLE_SHEET_ID", "")
SHEET_GID = 796604915

COLUMNS = {
    "name": 0,
    "company": 1,
    "last_contact": 2,
    "next_steps": 3,
    "status": 4,
    "notes": 5,
    "email": 6,
}


def _get_service():
    return build("sheets", "v4", credentials=get_credentials())


def _get_sheet_name():
    service = _get_service()
    meta = service.spreadsheets().get(spreadsheetId=SHEET_ID).execute()
    for sheet in meta["sheets"]:
        if sheet["properties"]["sheetId"] == SHEET_GID:
            return sheet["properties"]["title"]
    return meta["sheets"][0]["properties"]["title"]


def get_contacts():
    service = _get_service()
    sheet_name = _get_sheet_name()

    result = (
        service.spreadsheets()
        .values()
        .get(spreadsheetId=SHEET_ID, range=f"{sheet_name}!A:G")
        .execute()
    )
    rows = result.get("values", [])
    if not rows:
        return []

    contacts = []
    for i, row in enumerate(rows[1:], start=2):
        while len(row) < 7:
            row.append("")
        contacts.append(
            {
                "row": i,
                "name": row[0],
                "company": row[1],
                "last_contact": row[2],
                "next_steps": row[3],
                "status": row[4],
                "notes": row[5],
                "email": row[6],
            }
        )
    return contacts


def update_contact(row, fields):
    service = _get_service()
    sheet_name = _get_sheet_name()

    for field, value in fields.items():
        if field not in COLUMNS:
            continue
        col_letter = chr(ord("A") + COLUMNS[field])
        service.spreadsheets().values().update(
            spreadsheetId=SHEET_ID,
            range=f"{sheet_name}!{col_letter}{row}",
            valueInputOption="USER_ENTERED",
            body={"values": [[value]]},
        ).execute()


def ensure_email_column():
    service = _get_service()
    sheet_name = _get_sheet_name()

    result = (
        service.spreadsheets()
        .values()
        .get(spreadsheetId=SHEET_ID, range=f"{sheet_name}!G1")
        .execute()
    )
    values = result.get("values", [])
    if not values or (values[0] and values[0][0].lower() != "email"):
        service.spreadsheets().values().update(
            spreadsheetId=SHEET_ID,
            range=f"{sheet_name}!G1",
            valueInputOption="USER_ENTERED",
            body={"values": [["Email"]]},
        ).execute()
