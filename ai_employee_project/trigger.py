#!/usr/bin/env python3
"""
Trigger for Claude Code processing.
Calls Claude Code to process Needs_Action/ folder.
Run via cron, PM2, or manually.
"""

import os
import sys
import subprocess
import logging
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

VAULT_PATH = os.getenv('VAULT_PATH')
if not VAULT_PATH:
    print('ERROR: VAULT_PATH not set in .env')
    sys.exit(1)

LOG_DIR = Path(VAULT_PATH) / 'Logs'
LOG_DIR.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format='[%(asctime)s] TRIGGER: %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S',
    handlers=[
        logging.FileHandler(LOG_DIR / 'trigger.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger('trigger')


def needs_action_has_files() -> bool:
    """Check if Needs_Action/ has any FILE_*.md files."""
    needs_action = Path(VAULT_PATH) / 'Needs_Action'
    if not needs_action.exists():
        return False
    return any(needs_action.glob('FILE_*.md'))


def trigger_claude():
    """Call Claude Code to process Needs_Action/ folder."""
    if not needs_action_has_files():
        logger.info('No FILE_* tasks in Needs_Action/ — skipping')
        return True

    logger.info('Triggering Claude Code to process Needs_Action/')
    try:
        result = subprocess.run(
            [
                'claude', '--print',
                'Process all FILE_* tasks in Needs_Action/ following CLAUDE.md instructions. '
                'Classify each task, route to correct folder, move original to Done/, '
                'update Dashboard.md, log to Logs/activity.md.'
            ],
            cwd=VAULT_PATH,
            capture_output=True,
            text=True,
            timeout=300
        )

        if result.returncode == 0:
            logger.info('Claude Code completed successfully')
            return True
        else:
            logger.error(f'Claude Code failed with code {result.returncode}')
            if result.stderr:
                logger.error(f'stderr: {result.stderr[:200]}')
            return False

    except subprocess.TimeoutExpired:
        logger.error('Claude Code timed out after 300 seconds')
        return False
    except FileNotFoundError:
        logger.error('claude command not found — is Claude Code installed?')
        return False
    except Exception as e:
        logger.error(f'Trigger failed: {e}')
        return False


if __name__ == '__main__':
    success = trigger_claude()
    sys.exit(0 if success else 1)