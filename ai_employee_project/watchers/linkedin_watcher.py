#!/usr/bin/env python3
"""
LinkedIn Watcher Generator for Personal AI Employee.

Silver Tier Feature: "Automatically Post on LinkedIn about business to generate sales"

This watcher generates LinkedIn post task files in Needs_Action/ for Claude to process.
The executor handles Approved/ tasks and posts via Playwright MCP.

Reference: Building Autonomous FTEs in 2026.md, Silver Tier #3
"""

import os
import sys
import logging
import time
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

VAULT_PATH = os.getenv('VAULT_PATH')
CHECK_INTERVAL = int(os.getenv('LINKEDIN_CHECK_INTERVAL', '86400'))
LOG_DIR = Path(VAULT_PATH) / 'Logs'
LOG_DIR.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format='[%(asctime)s] LINKEDIN_GENERATOR: %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S',
    handlers=[
        logging.FileHandler(LOG_DIR / 'linkedin.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger('linkedin_generator')


def generate_linkedin_task():
    """Generate ONE LinkedIn post task file in Needs_Action/."""
    vault = Path(VAULT_PATH)
    needs_action = vault / 'Needs_Action'
    needs_action.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f'FILE_linkedin_{timestamp}.md'
    task_file = needs_action / filename

    content = f'''---
type: file_task
source: linkedin
original_name: linkedin_{timestamp}.md
created: {datetime.now().isoformat()}
priority: medium
status: needs_action
---

# LinkedIn Post Task

Generate a professional LinkedIn post about AI automation for businesses.

Topic: AI automation for businesses
Goal: Generate leads
Tone: Professional
Target Audience: Founders, startups

Requirements:
- Keep it concise (2-3 paragraphs)
- Include a call to action
- Use professional hashtags (#AI, #Automation, #BusinessGrowth)
'''

    try:
        task_file.write_text(content, encoding='utf-8')
        logger.info(f'Task generated: {filename}')
        return True
    except Exception as e:
        logger.error(f'Failed to generate task: {e}')
        return False


def main():
    """Main entry point."""
    logger.info('LinkedIn Generator started')
    logger.info(f'Vault: {VAULT_PATH}')
    logger.info(f'Check interval: {CHECK_INTERVAL}s')

    while True:
        try:
            generate_linkedin_task()
        except Exception as e:
            logger.error(f'Error: {e}')
        time.sleep(CHECK_INTERVAL)


if __name__ == '__main__':
    main()
