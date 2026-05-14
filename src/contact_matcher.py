def match_email_to_contact(email, contacts):
    sender_email = email["sender_email"].lower().strip()
    sender_name = email["sender_name"].lower().strip()

    # 1. Exact email match
    for contact in contacts:
        if contact["email"] and contact["email"].lower().strip() == sender_email:
            return contact

    # 2. Full name match
    for contact in contacts:
        if not contact["name"]:
            continue
        contact_name = contact["name"].lower().strip()
        if contact_name == sender_name:
            return contact

    # 3. First + last name match (handles "Josh Hollenberg" matching "Josh H.")
    sender_parts = sender_name.split()
    for contact in contacts:
        if not contact["name"]:
            continue
        contact_parts = contact["name"].lower().strip().split()

        if not sender_parts or not contact_parts:
            continue

        # First name must match
        if sender_parts[0] != contact_parts[0]:
            continue

        # If contact only has first name, first name match is sufficient
        if len(contact_parts) == 1:
            return contact

        # Both have last names — they must match
        if len(sender_parts) > 1 and sender_parts[-1] == contact_parts[-1]:
            return contact

    return None
