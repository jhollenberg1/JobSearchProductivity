import os
from datetime import datetime
from notion_client import Client

NOTION_TOKEN = os.environ.get("NOTION_TOKEN", "")
NOTION_PAGE_ID = os.environ.get("NOTION_PAGE_ID", "")

_client = None


def _get_client():
    global _client
    if _client is None:
        _client = Client(auth=NOTION_TOKEN)
    return _client


def _format_page_id(page_id):
    raw = page_id.replace("-", "")
    return f"{raw[:8]}-{raw[8:12]}-{raw[12:16]}-{raw[16:20]}-{raw[20:]}"


def get_or_create_database():
    notion = _get_client()
    page_id = _format_page_id(NOTION_PAGE_ID)

    results = notion.search(
        query="Networking Contacts",
        filter={"property": "object", "value": "database"},
    ).get("results", [])

    for db in results:
        parent = db.get("parent", {})
        if parent.get("type") == "page_id" and parent.get("page_id", "").replace(
            "-", ""
        ) == NOTION_PAGE_ID.replace("-", ""):
            return db["id"]

    db = notion.databases.create(
        parent={"type": "page_id", "page_id": page_id},
        title=[{"type": "text", "text": {"content": "Networking Contacts"}}],
        properties={
            "Name": {"title": {}},
            "Company": {"rich_text": {}},
            "Last Contact": {"date": {}},
            "Next Steps": {
                "select": {
                    "options": [
                        {"name": "Nothing", "color": "gray"},
                        {"name": "To follow up", "color": "yellow"},
                        {"name": "Waiting", "color": "blue"},
                    ]
                }
            },
            "Status": {"rich_text": {}},
            "Notes": {"rich_text": {}},
            "Email": {"email": {}},
        },
    )
    return db["id"]


def upsert_contact(db_id, contact):
    if not contact.get("name"):
        return

    notion = _get_client()
    results = notion.databases.query(
        database_id=db_id,
        filter={"property": "Name", "title": {"equals": contact["name"]}},
    ).get("results", [])

    properties = _build_properties(contact)

    if results:
        notion.pages.update(page_id=results[0]["id"], properties=properties)
    else:
        notion.pages.create(
            parent={"database_id": db_id}, properties=properties
        )


def _build_properties(contact):
    props = {
        "Name": {"title": [{"text": {"content": contact["name"]}}]},
    }

    if contact.get("company"):
        props["Company"] = {
            "rich_text": [{"text": {"content": contact["company"]}}]
        }

    if contact.get("last_contact"):
        try:
            date_obj = datetime.strptime(contact["last_contact"], "%m/%d/%Y")
            props["Last Contact"] = {"date": {"start": date_obj.strftime("%Y-%m-%d")}}
        except ValueError:
            pass

    if contact.get("next_steps"):
        props["Next Steps"] = {"select": {"name": contact["next_steps"]}}

    if contact.get("status"):
        props["Status"] = {
            "rich_text": [{"text": {"content": contact["status"]}}]
        }

    if contact.get("notes"):
        # Notion rich_text has a 2000 char limit per block
        notes = contact["notes"][:2000]
        props["Notes"] = {"rich_text": [{"text": {"content": notes}}]}

    if contact.get("email"):
        props["Email"] = {"email": contact["email"]}

    return props


def sync_all_contacts(contacts):
    db_id = get_or_create_database()
    for contact in contacts:
        upsert_contact(db_id, contact)
    return db_id
