import os
import json
from pathlib import Path
from dotenv import load_dotenv
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build

load_dotenv()

SCOPES = [
    'https://www.googleapis.com/auth/gmail.readonly',
    'https://www.googleapis.com/auth/gmail.send',
    'https://www.googleapis.com/auth/gmail.modify'
]

PROJECT_DIR = Path(__file__).parent
CREDENTIALS_PATH = os.getenv('CREDENTIALS_PATH', str(PROJECT_DIR / 'credentials.json'))
TOKEN_PATH = Path(os.getenv('TOKEN_PATH', str(PROJECT_DIR / 'token.json')))


def authenticate():
    creds = None

    # Check if token already exists
    if TOKEN_PATH.exists():
        print(f'Found existing token at: {TOKEN_PATH}')
        creds = Credentials.from_authorized_user_file(str(TOKEN_PATH), SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            # Refresh expired token silently — no browser needed
            print('Token expired refreshing...')
            creds.refresh(Request())
            print('Token refreshed successfully')
        else:
            # First time auth — use out-of-band flow
            # This fixes WSL localhost connection issue
            print('No token found starting OAuth flow...')
            print()

            flow = InstalledAppFlow.from_client_secrets_file(
                CREDENTIALS_PATH, SCOPES
            )

            # Use out-of-band redirect instead of localhost server
            # Fixes: ERR_CONNECTION_REFUSED in WSL environment
            flow.redirect_uri = 'urn:ietf:wg:oauth:2.0:oob'
            auth_url, _ = flow.authorization_url(
                access_type='offline',
                include_granted_scopes='true'
            )

            print('=' * 60)
            print('AUTHORIZATION REQUIRED')
            print('=' * 60)
            print()
            print('Step 1: Copy this URL and open it in your Windows browser:')
            print()
            print(auth_url)
            print()
            print('Step 2: Sign in with your Gmail account')
            print('Step 3: Click Continue on the unverified app warning')
            print('Step 4: Grant all three permissions')
            print('Step 5: Google will show an AUTHORIZATION CODE on screen')
            print('Step 6: Copy that code and paste it below')
            print()

            auth_code = input('Paste the authorization code here: ').strip()

            flow.fetch_token(code=auth_code)
            creds = flow.credentials

        # Save token for future runs
        with open(TOKEN_PATH, 'w') as token:
            token.write(creds.to_json())
        print(f'token.json saved to: {TOKEN_PATH}')

    return creds


def test_connection(creds):
    print()
    print('Testing Gmail API connection...')
    print('-' * 40)
    service = build('gmail', 'v1', credentials=creds)

    profile = service.users().getProfile(userId='me').execute()
    print(f'Connected as:     {profile["emailAddress"]}')
    print(f'Total messages:   {profile["messagesTotal"]}')

    results = service.users().messages().list(
        userId='me', q='is:unread is:important', maxResults=5
    ).execute()
    messages = results.get('messages', [])
    print(f'Unread important: {len(messages)} found')

    if messages:
        print()
        print('Sample unread important emails:')
        for msg in messages[:3]:
            full = service.users().messages().get(
                userId='me', id=msg['id'],
                format='metadata',
                metadataHeaders=['From', 'Subject']
            ).execute()
            headers = {
                h['name']: h['value']
                for h in full['payload']['headers']
            }
            print(f'  From:    {headers.get("From", "Unknown")[:60]}')
            print(f'  Subject: {headers.get("Subject", "No Subject")[:60]}')

    print()
    print('Gmail API test PASSED')


if __name__ == '__main__':
    print('=' * 50)
    print('Gmail Authentication Test')
    print('AI Employee System Bronze Tier')
    print('=' * 50)
    print()

    if not Path(CREDENTIALS_PATH).exists():
        print(f'ERROR: credentials.json not found at:')
        print(f'       {CREDENTIALS_PATH}')
        print()
        print('Make sure you:')
        print('1. Downloaded credentials from Google Cloud Console')
        print('2. Copied it to the ai_employee_project folder')
        print('3. Named it credentials.json')
        exit(1)

    print(f'credentials.json found at: {CREDENTIALS_PATH}')
    print()

    creds = authenticate()
    test_connection(creds)