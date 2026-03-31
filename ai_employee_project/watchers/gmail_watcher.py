#!/usr/bin/env python3
"""
Gmail Watcher for Personal AI Employee.
Monitors Gmail for important unread emails and creates action files in Needs_Action folder.
"""

import os
import logging
import json
import time
from pathlib import Path
from datetime import datetime
from typing import Optional
from abc import ABC, abstractmethod

from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Configuration from environment
VAULT_PATH = os.getenv('VAULT_PATH')
CREDENTIALS_PATH = os.getenv('CREDENTIALS_PATH', 'credentials.json')
TOKEN_PATH = os.getenv('TOKEN_PATH', str(Path(__file__).parent.parent / 'token.json'))
DRY_RUN = os.getenv('DRY_RUN', 'false').lower() == 'true'
CHECK_INTERVAL = int(os.getenv('CHECK_INTERVAL', '120'))
MARK_READ = os.getenv('MARK_READ', 'false').lower() == 'true'
GMAIL_QUERY = os.getenv('GMAIL_QUERY', 'is:unread is:important')
PROCESSED_IDS_FILE = os.path.join(VAULT_PATH, 'Logs', 'processed_ids.json') if VAULT_PATH else None

# Gmail OAuth scopes
SCOPES = [
    'https://www.googleapis.com/auth/gmail.readonly',
    'https://www.googleapis.com/auth/gmail.send',
    'https://www.googleapis.com/auth/gmail.modify'
]

# Import base watcher
try:
    from watchers.base_watcher import BaseWatcher
except ImportError:
    class BaseWatcher(ABC):
        def __init__(self, vault_path: str, check_interval: int = 60):
            self.vault_path = Path(vault_path)
            self.needs_action = self.vault_path / 'Needs_Action'
            self.needs_action.mkdir(parents=True, exist_ok=True)
            self.check_interval = check_interval
            self.logger = logging.getLogger(self.__class__.__name__)

        @abstractmethod
        def check_for_updates(self) -> list:
            pass

        @abstractmethod
        def create_action_file(self, item) -> Path:
            pass

        def run(self):
            self.logger.info(f'Starting {self.__class__.__name__}')
            while True:
                try:
                    items = self.check_for_updates()
                    for item in items:
                        self.create_action_file(item)
                except Exception as e:
                    self.logger.error(f'Error: {e}')
                time.sleep(self.check_interval)


class GmailWatcher(BaseWatcher):
    def __init__(self, vault_path: Optional[str] = None, credentials_path: Optional[str] = None):
        """Initialize Gmail watcher.

        Args:
            vault_path: Path to Obsidian vault (default from VAULT_PATH env var)
            credentials_path: Path to Gmail API credentials JSON — NOT USED for auth.
                              Kept for backward compatibility. Auth uses token.json.
        """
        vault = vault_path or VAULT_PATH
        if not vault:
            raise ValueError(
                "Vault path must be provided via vault_path argument "
                "or VAULT_PATH environment variable"
            )

        super().__init__(vault, check_interval=CHECK_INTERVAL)

        # ── TOKEN PATH ──────────────────────────────────────────────
        self.token_path = TOKEN_PATH

        # Verify token.json exists
        if not Path(self.token_path).exists():
            raise FileNotFoundError(
                f"\n\ntoken.json not found at: {self.token_path}\n"
                f"Run gmail_auth_test.py first to generate it.\n"
                f"Command: uv run python gmail_auth_test.py\n"
            )

        # Load token.json
        self.creds = Credentials.from_authorized_user_file(
            self.token_path, SCOPES
        )

        # Refresh token if expired
        if self.creds.expired and self.creds.refresh_token:
            self.logger.info('Token expired — refreshing silently...')
            self.creds.refresh(Request())
            with open(self.token_path, 'w') as token:
                token.write(self.creds.to_json())
            self.logger.info('Token refreshed and saved')

        # Build Gmail API service
        self.service = build('gmail', 'v1', credentials=self.creds)

        # Load processed IDs from disk
        self.processed_ids = self._load_processed_ids()

        # Load known contacts from Company_Handbook.md
        self.known_contacts = self._load_known_contacts()

        self.logger.info(f'GmailWatcher initialized')
        self.logger.info(f'Vault:           {vault}')
        self.logger.info(f'Token:           {self.token_path}')
        self.logger.info(f'Check interval:  {CHECK_INTERVAL}s')
        self.logger.info(f'Gmail query:     {GMAIL_QUERY}')
        self.logger.info(f'Known contacts:  {len(self.known_contacts)} loaded')
        self.logger.info(f'Processed IDs:   {len(self.processed_ids)} loaded')

        if DRY_RUN:
            self.logger.info('DRY_RUN mode enabled — no files will be written')

    # ── PROCESSED IDS ───────────────────────────────────────────────

    def _load_processed_ids(self) -> set:
        """Load processed email IDs from disk — survives restarts."""
        if PROCESSED_IDS_FILE and Path(PROCESSED_IDS_FILE).exists():
            try:
                with open(PROCESSED_IDS_FILE, 'r') as f:
                    data = json.load(f)
                    return set(data.get('processed_ids', []))
            except Exception as e:
                self.logger.warning(f'Could not load processed IDs: {e}')
        return set()

    def _save_processed_ids(self):
        """Save processed email IDs to disk."""
        if not PROCESSED_IDS_FILE:
            return
        try:
            Path(PROCESSED_IDS_FILE).parent.mkdir(parents=True, exist_ok=True)
            with open(PROCESSED_IDS_FILE, 'w') as f:
                json.dump({'processed_ids': list(self.processed_ids)}, f)
        except Exception as e:
            self.logger.warning(f'Could not save processed IDs: {e}')

    def _add_processed_id(self, message_id: str):
        """Add message ID to processed set and save to disk."""
        self.processed_ids.add(message_id)
        self._save_processed_ids()

    # ── KNOWN CONTACTS ──────────────────────────────────────────────

    def _load_known_contacts(self) -> list:
        """Load known contacts from Company_Handbook.md Section 6."""
        contacts = []
        handbook_path = Path(self.vault_path) / 'Company_Handbook.md'

        if not handbook_path.exists():
            return contacts

        try:
            content = handbook_path.read_text()
            in_contacts = False

            for line in content.split('\n'):
                if '## 6. Known Contacts' in line:
                    in_contacts = True
                    continue
                if in_contacts and line.startswith('## '):
                    break
                if in_contacts and ' — ' in line and '@' in line:
                    parts = line.strip('- ').split(' — ')
                    if len(parts) >= 2:
                        email = parts[1].strip()
                        if '@' in email and '[' not in email:
                            contacts.append(email.lower())
        except Exception as e:
            self.logger.warning(f'Could not load known contacts: {e}')

        return contacts

    # ── PRIORITY DETECTION ──────────────────────────────────────────

    def _determine_priority(self, headers: dict) -> str:
        """
        Determine priority based on Company_Handbook.md rules.

        HIGH priority if:
        - From a known contact
        - Subject contains urgent keywords

        NORMAL priority otherwise.
        """
        from_header = headers.get('From', '').lower()
        subject = headers.get('Subject', '').lower()

        # Check known contacts
        for contact in self.known_contacts:
            if contact in from_header:
                return 'high'

        # Check urgent keywords
        urgent_keywords = ['urgent', 'asap', 'emergency', 'important', 'invoice', 'payment']
        for keyword in urgent_keywords:
            if keyword in subject:
                return 'high'

        return 'normal'

    # ── MARK AS READ ────────────────────────────────────────────────

    def _mark_as_read(self, message_id: str):
        """Mark email as read after processing — only if MARK_READ=true."""
        if not MARK_READ:
            return
        try:
            self.service.users().messages().modify(
                userId='me',
                id=message_id,
                body={'removeLabelIds': ['UNREAD']}
            ).execute()
            self.logger.info(f'Marked as read: {message_id}')
        except Exception as e:
            self.logger.warning(f'Could not mark as read: {e}')

    # ── CORE WATCHER METHODS ────────────────────────────────────────

    def check_for_updates(self) -> list:
        """Check Gmail for new important unread emails."""
        self.logger.info('Checking for new emails...')
        try:
            results = self.service.users().messages().list(
                userId='me',
                q=GMAIL_QUERY
            ).execute()
            messages = results.get('messages', [])

            # Filter already processed
            new_messages = [
                m for m in messages
                if m['id'] not in self.processed_ids
            ]

            if new_messages:
                self.logger.info(f'Found {len(new_messages)} new important emails')
            else:
                self.logger.info('No new emails found')

            return new_messages

        except Exception as e:
            self.logger.error(f'Error checking Gmail: {e}')
            return []

    def create_action_file(self, message) -> Path:
        """Create a markdown action file for the email in Needs_Action folder.

        Updated for Silver-level requirements with strict format.
        """
        # Fetch full message
        msg = self.service.users().messages().get(
            userId='me',
            id=message['id']
        ).execute()

        # Extract headers
        headers = {
            h['name']: h['value']
            for h in msg['payload']['headers']
        }

        # Parse received date
        email_date = headers.get('Date', datetime.now().isoformat())
        try:
            from email.utils import parsedate_to_datetime
            email_dt = parsedate_to_datetime(email_date)
            received_iso = email_dt.isoformat()
        except Exception:
            received_iso = datetime.now().isoformat()

        # Determine priority
        priority = self._determine_priority(headers)

        # Extract and clean email body
        body = self._extract_email_body(msg)

        # ✅ FIXED: Silver-level compliant format
        content = f'''---
type: file_task
source: gmail
email_id: {message["id"]}
sender: {headers.get('From', 'Unknown')}
subject: {headers.get('Subject', 'No Subject')}
received: {received_iso}
priority: {priority}
original_name: email_{message["id"]}.md
created: {datetime.now().isoformat()}
status: needs_action
---

Email Body:
{body}
'''

        # ✅ FIXED: Filename with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f'FILE_email_{timestamp}_{message["id"]}.md'
        filepath = self.needs_action / filename

        if DRY_RUN:
            self.logger.info(f'[DRY RUN] Would create Needs_Action/{filename}')
            self.logger.info(f' From:     {headers.get("From", "Unknown")}')
            self.logger.info(f' Subject:  {headers.get("Subject", "No Subject")}')
            self.logger.info(f' Priority: {priority}')
        else:
            filepath.write_text(content, encoding="utf-8")
            self.logger.info(f'Created Needs_Action/{filename}')
            self.logger.info(f' From:     {headers.get("From", "Unknown")}')
            self.logger.info(f' Subject:  {headers.get("Subject", "No Subject")}')
            self.logger.info(f' Priority: {priority}')
            self._mark_as_read(message['id'])

        # Track as processed — persists to disk
        self._add_processed_id(message['id'])
        return filepath

    def _extract_email_body(self, msg: dict) -> str:
        """Extract and clean email body from message.

        Removes HTML tags, trims whitespace, keeps meaningful content only.
        """
        body = ""
        
        # Try to get body from parts
        if 'parts' in msg['payload']:
            for part in msg['payload']['parts']:
                if part['mimeType'] == 'text/plain' and 'body' in part:
                    data = part['body'].get('data', '')
                    if data:
                        import base64
                        body = base64.urlsafe_b64decode(data).decode('utf-8', errors='ignore')
                        break
                elif part['mimeType'] == 'text/html' and 'body' in part and not body:
                    data = part['body'].get('data', '')
                    if data:
                        import base64
                        html = base64.urlsafe_b64decode(data).decode('utf-8', errors='ignore')
                        # Simple HTML tag removal
                        import re
                        body = re.sub(r'<[^>]+>', '', html)
                        body = re.sub(r'\s+', ' ', body)
                        body = body.strip()
        elif 'body' in msg['payload']:
            data = msg['payload']['body'].get('data', '')
            if data:
                import base64
                body = base64.urlsafe_b64decode(data).decode('utf-8', errors='ignore')
        
        # Fallback to snippet if no body found
        if not body:
            body = msg.get('snippet', '')
        
        # Clean up whitespace
        body = ' '.join(body.split())
        
        return body if body else '(No content)'


def main():
    """Main entry point for the Gmail watcher."""
    logging.basicConfig(
        level=logging.INFO,
        format='[%(asctime)s] GMAIL: %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )

    try:
        watcher = GmailWatcher()
        watcher.run()
    except KeyboardInterrupt:
        logging.info('Gmail watcher stopped by user')
    except FileNotFoundError as e:
        logging.error(str(e))
    except Exception as e:
        logging.error(f'Fatal error: {e}')
        raise


if __name__ == '__main__':
    main()