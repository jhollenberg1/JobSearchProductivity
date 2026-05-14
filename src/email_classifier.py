import os
import json
import anthropic

_client = None


def _get_client():
    global _client
    if _client is None:
        _client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
    return _client


def classify_email(email):
    prompt = f"""You are helping a job seeker classify emails.

Email:
- From: {email['sender_name']} <{email['sender_email']}>
- Subject: {email['subject']}
- Preview: {email['snippet']}

Is this email related to networking or job searching? This includes responses from professional
contacts, job opportunities or referrals, follow-ups from networking conversations, recruiters,
hiring managers, or company contacts related to applications.

Respond with JSON only, no other text:
{{
  "is_relevant": true or false,
  "contact_name": "name if identifiable, else null",
  "company": "company if identifiable, else null",
  "summary": "one sentence summary if relevant, else null",
  "suggested_next_steps": "Nothing, To follow up, or Waiting — pick one based on context, else null"
}}"""

    message = _get_client().messages.create(
        model="claude-sonnet-4-6",
        max_tokens=256,
        messages=[{"role": "user", "content": prompt}],
    )

    try:
        return json.loads(message.content[0].text)
    except (json.JSONDecodeError, IndexError):
        return {"is_relevant": False}
