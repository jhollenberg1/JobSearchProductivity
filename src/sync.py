from datetime import datetime
from src import gmail_client, sheets_client, notion_client, email_classifier, contact_matcher


def run_sync():
    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M')}] Starting job search sync...")

    # 1. Load contacts and ensure Email column exists
    print("Loading contacts from Google Sheets...")
    sheets_client.ensure_email_column()
    contacts = sheets_client.get_contacts()
    print(f"  {len(contacts)} contacts loaded")

    # 2. Fetch recent emails
    print("Fetching recent emails from Gmail...")
    emails = gmail_client.fetch_recent_emails(days=3)
    print(f"  {len(emails)} emails fetched")

    # 3. Classify and match
    updates = []
    for email in emails:
        classification = email_classifier.classify_email(email)
        if not classification.get("is_relevant"):
            continue

        contact = contact_matcher.match_email_to_contact(email, contacts)
        if not contact:
            print(
                f"  No match found for {email['sender_name']} <{email['sender_email']}>"
            )
            continue

        fields = {
            "last_contact": email["date"].strftime("%m/%d/%Y"),
        }

        if not contact["email"] and email["sender_email"]:
            fields["email"] = email["sender_email"]

        if classification.get("summary"):
            date_prefix = email["date"].strftime("%m/%d")
            new_note = f"{date_prefix}: {classification['summary']}"
            existing = contact["notes"].strip()
            fields["notes"] = f"{existing}\n{new_note}".strip() if existing else new_note

        updates.append({"row": contact["row"], "contact_name": contact["name"], "fields": fields})
        print(f"  Matched: {email['sender_name']} → {contact['name']}")

    # 4. Write updates to sheet
    if updates:
        print(f"Writing {len(updates)} updates to Google Sheets...")
        for update in updates:
            sheets_client.update_contact(update["row"], update["fields"])
            # Keep local contacts list in sync for Notion step
            for c in contacts:
                if c["row"] == update["row"]:
                    c.update(update["fields"])

    # 5. Sync all contacts to Notion
    print("Syncing contacts to Notion...")
    notion_client.sync_all_contacts(contacts)

    print(f"Done. {len(updates)} contact(s) updated.")
    return len(updates)
