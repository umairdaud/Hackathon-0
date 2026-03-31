#!/usr/bin/env python3
"""
Executor for Approved Tasks.

Monitors Approved/ folder and executes approved actions including LinkedIn posting.
Handles different action types by routing to appropriate MCP handlers.
"""

import os
import sys
import logging
import time
import json
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

VAULT_PATH = os.getenv('VAULT_PATH')
CHECK_INTERVAL = int(os.getenv('EXECUTOR_CHECK_INTERVAL', '60'))
LOG_DIR = Path(VAULT_PATH) / 'Logs'
LOG_DIR.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format='[%(asctime)s] EXECUTOR: %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S',
    handlers=[
        logging.FileHandler(LOG_DIR / 'linkedin.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger('executor')


def parse_action_payload(content: str) -> dict:
    """Parse action payload from approved file content."""
    action = {}
    lines = content.split('\n')

    for line in lines:
        if line.strip().startswith('action:'):
            action['type'] = line.split(':', 1)[1].strip()
        elif line.strip().startswith('to:'):
            action['to'] = line.split(':', 1)[1].strip()
        elif line.strip().startswith('subject:'):
            action['subject'] = line.split(':', 1)[1].strip()
        elif line.strip().startswith('body:'):
            action['body'] = line.split(':', 1)[1].strip()
        elif line.strip().startswith('original_subject:'):
            action['original_subject'] = line.split(':', 1)[1].strip()

    # Extract LinkedIn post content
    if '## Post Content' in content:
        parts = content.split('## Post Content')
        if len(parts) > 1:
            post_section = parts[1]
            for i, line in enumerate(post_section.split('\n')):
                if line.startswith('##') or line.startswith('---'):
                    action['content'] = '\n'.join(post_section.split('\n')[:i]).strip()
                    break
            if 'content' not in action:
                action['content'] = post_section.strip()

    # Extract email reply content
    if '## Reply Content' in content:
        parts = content.split('## Reply Content')
        if len(parts) > 1:
            reply_section = parts[1]
            for i, line in enumerate(reply_section.split('\n')):
                if line.startswith('##') or line.startswith('---'):
                    action['body'] = '\n'.join(reply_section.split('\n')[:i]).strip()
                    break
            if 'body' not in action:
                action['body'] = reply_section.strip()

    # Extract proposed reply from approval files
    if '## Proposed Reply' in content and not action.get('body'):
        parts = content.split('## Proposed Reply')
        if len(parts) > 1:
            reply_section = parts[1].split('##')[0].strip()
            action['body'] = reply_section

    return action


def check_duplicate(content: str, done_folder: Path) -> bool:
    """Check for duplicate posts in Done/ folder."""
    try:
        result_files = sorted(done_folder.glob('RESULT_*.md'), key=lambda x: x.stat().st_mtime, reverse=True)[:3]

        for result_file in result_files:
            try:
                result_content = result_file.read_text(encoding='utf-8')
                if content.strip() == result_content.strip()[:len(content.strip())]:
                    return True
            except Exception:
                continue
    except Exception as e:
        logger.warning(f'Error checking duplicates: {e}')

    return False


def execute_linkedin_post(content: str, original_file: str) -> bool:
    """Execute LinkedIn post via MCP handler."""
    try:
        from mcp.linkedin import post_linkedin
        success = post_linkedin(content)
        logger.info('LinkedIn post completed successfully')
        return success
    except ImportError:
        logger.error('LinkedIn MCP handler not found')
        return False
    except Exception as e:
        logger.error(f'LinkedIn posting failed: {e}')
        return False


def execute_email_reply(to: str, subject: str, body: str, original_subject: str = None) -> bool:
    """Execute email reply via Gmail MCP handler."""
    try:
        from mcp.gmail import reply_email
        success = reply_email(to, subject, body, original_subject)
        logger.info('Email reply completed successfully')
        return success
    except ImportError:
        logger.error('Gmail MCP handler not found')
        return False
    except Exception as e:
        logger.error(f'Email reply failed: {e}')
        return False


def create_result_file(original_file: str, action: dict, success: bool, error: str = None) -> Path:
    """Create result file in Done/ folder."""
    vault = Path(VAULT_PATH)
    done_folder = vault / 'Done'
    done_folder.mkdir(parents=True, exist_ok=True)

    original_name = Path(original_file).name
    result_filename = f'RESULT_{original_name}'
    result_file = done_folder / result_filename

    timestamp = datetime.now().isoformat()

    action_type = action.get('type', 'unknown')

    if success:
        if action_type == 'reply_email':
            content = f'''---
type: result
original_task: {original_name}
action: {action_type}
status: completed
completed: {timestamp}
---

# Email Reply Sent Successfully

## Action Taken
Email reply sent via Gmail MCP.

## Details
- **To:** {action.get('to', 'N/A')}
- **Subject:** {action.get('subject', 'N/A')}
- **Completed At:** {timestamp}
- **Status:** Sent

## Reply Content
{action.get('body', 'N/A')}

---
*Generated by Executor - Email Reply Executed*
'''
        elif action_type == 'post_linkedin':
            content = f'''---
type: result
original_task: {original_name}
action: {action_type}
status: completed
completed: {timestamp}
---

# LinkedIn Post Executed Successfully

## Action Taken
LinkedIn post created and published.

## Details
- **Action:** {action_type}
- **Completed At:** {timestamp}
- **Status:** Posted

## Post Content
{action.get('content', 'N/A')}

---
*Generated by Executor - Approved Task Executed*
'''
        else:
            content = f'''---
type: result
original_task: {original_name}
action: {action_type}
status: completed
completed: {timestamp}
---

# Task Executed Successfully

## Details
- **Action:** {action_type}
- **Completed At:** {timestamp}
- **Status:** Success

---
*Generated by Executor - Task Executed*
'''
    else:
        content = f'''---
type: result
original_task: {original_name}
action: {action_type}
status: failed
completed: {timestamp}
---

# Task Execution Failed

## Error
{error or 'Unknown error'}

## Details
- **Action:** {action_type}
- **Failed At:** {timestamp}
- **Status:** Failed

---
*Generated by Executor - Task Failed*
'''

    try:
        result_file.write_text(content, encoding='utf-8')
        logger.info(f'Result file created: {result_filename}')
        return result_file
    except Exception as e:
        logger.error(f'Failed to create result file: {e}')
        return None


def process_approved_files():
    """Process all files in Approved/ folder."""
    vault = Path(VAULT_PATH)
    approved_folder = vault / 'Approved'

    if not approved_folder.exists():
        return

    done_folder = vault / 'Done'

    for approved_file in approved_folder.glob('*.md'):
        if approved_file.name.startswith('.'):
            continue

        try:
            logger.info(f'Processing: {approved_file.name}')

            content = approved_file.read_text(encoding='utf-8')
            action = parse_action_payload(content)

            if not action.get('type'):
                logger.warning(f'No action payload found in {approved_file.name}')
                continue

            # Handle LinkedIn posts
            if action['type'] == 'post_linkedin':
                post_content = action.get('content')
                if not post_content:
                    logger.error(f'No content found in {approved_file.name}')
                    continue

                if check_duplicate(post_content, done_folder):
                    logger.info(f'Duplicate detected, skipping: {approved_file.name}')
                    continue

                logger.info('Executing LinkedIn post...')
                success = execute_linkedin_post(post_content, approved_file.name)

                if success:
                    logger.info('LinkedIn post successful')
                    create_result_file(approved_file.name, action, True)
                else:
                    logger.error('LinkedIn post failed')
                    create_result_file(approved_file.name, action, False, 'Posting failed')

                # Move approval file to Done/ to prevent re-execution
                try:
                    done_folder = vault / 'Done'
                    done_folder.mkdir(parents=True, exist_ok=True)
                    dest = done_folder / approved_file.name
                    approved_file.rename(dest)
                    logger.info(f'Moved {approved_file.name} to Done/')
                except Exception as e:
                    logger.error(f'Failed to move {approved_file.name} to Done/: {e}')

            # Handle email replies
            elif action['type'] == 'reply_email':
                to = action.get('to')
                subject = action.get('subject')
                body = action.get('body')
                original_subject = action.get('original_subject')

                if not all([to, subject, body]):
                    logger.error(f'Missing email fields in {approved_file.name}')
                    logger.error(f'  To: {to}, Subject: {subject}, Body: {body is not None}')
                    continue

                logger.info(f'Executing email reply to: {to}')
                success = execute_email_reply(to, subject, body, original_subject)

                if success:
                    logger.info('Email reply successful')
                    create_result_file(approved_file.name, action, True)
                else:
                    logger.error('Email reply failed')
                    create_result_file(approved_file.name, action, False, 'Email sending failed')

                # Move approval file to Done/ to prevent re-execution
                try:
                    done_folder = vault / 'Done'
                    done_folder.mkdir(parents=True, exist_ok=True)
                    dest = done_folder / approved_file.name
                    approved_file.rename(dest)
                    logger.info(f'Moved {approved_file.name} to Done/')
                except Exception as e:
                    logger.error(f'Failed to move {approved_file.name} to Done/: {e}')

            else:
                logger.warning(f'Unknown action type: {action["type"]}')

                # Move approval file to Done/ to prevent re-execution
                try:
                    done_folder = vault / 'Done'
                    done_folder.mkdir(parents=True, exist_ok=True)
                    dest = done_folder / approved_file.name
                    approved_file.rename(dest)
                    logger.info(f'Moved {approved_file.name} to Done/')
                except Exception as e:
                    logger.error(f'Failed to move {approved_file.name} to Done/: {e}')

        except Exception as e:
            logger.error(f'Error processing {approved_file.name}: {e}')


def main():
    """Main entry point."""
    logger.info('Executor started')
    logger.info(f'Vault: {VAULT_PATH}')
    logger.info(f'Check interval: {CHECK_INTERVAL}s')

    while True:
        try:
            process_approved_files()
        except Exception as e:
            logger.error(f'Error: {e}')
        time.sleep(CHECK_INTERVAL)


if __name__ == '__main__':
    main()
