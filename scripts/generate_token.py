"""
Run this script once locally to authorize Gmail + Sheets access.

    python scripts/generate_token.py

A browser window will open. Log in and approve access.
The token is saved to config/token.json and printed so you can
paste it into GitHub Secrets as GOOGLE_TOKEN_JSON.
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/spreadsheets",
]


def main():
    if not os.path.exists("config/credentials.json"):
        print("ERROR: config/credentials.json not found.")
        print("Download your OAuth client secret from Google Cloud Console and save it there.")
        sys.exit(1)

    flow = InstalledAppFlow.from_client_secrets_file("config/credentials.json", SCOPES)
    creds = flow.run_local_server(port=0)

    os.makedirs("config", exist_ok=True)
    with open("config/token.json", "w") as f:
        f.write(creds.to_json())

    print("\nToken saved to config/token.json")
    print("\n" + "=" * 60)
    print("Copy everything below into GitHub Secrets as GOOGLE_TOKEN_JSON:")
    print("=" * 60)
    print(creds.to_json())
    print("=" * 60)


if __name__ == "__main__":
    main()
