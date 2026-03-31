#!/usr/bin/env python3
"""
LinkedIn MCP Handler.

Posts content to LinkedIn using Playwright MCP.
"""

import os
import sys
import logging
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

VAULT_PATH = os.getenv('VAULT_PATH')
LOG_DIR = Path(VAULT_PATH) / 'Logs'
LOG_DIR.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format='[%(asctime)s] LINKEDIN_MCP: %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S',
    handlers=[
        logging.FileHandler(LOG_DIR / 'linkedin.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger('linkedin_mcp')


def post_linkedin(content: str) -> bool:
    """
    Post content to LinkedIn using Playwright MCP.

    Args:
        content: The post content to share

    Returns:
        True if successful, False otherwise
    """
    try:
        from playwright.sync_api import sync_playwright

        logger.info('Opening LinkedIn homepage...')
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=False)
            page = browser.new_page()
            page.goto('https://www.linkedin.com')

            logger.info('Waiting for full load...')
            page.wait_for_load_state('networkidle', timeout=30000)

            logger.info('Clicking "Start a post" button...')
            page.wait_for_selector('button[aria-label*="Start a post"], button[data-control-name="share"], .share-box-feed__open', timeout=30000)
            page.click('button[aria-label*="Start a post"], button[data-control-name="share"], .share-box-feed__open')

            logger.info('Waiting for post input/modal...')
            page.wait_for_selector('.ql-editor, .share-box-feed__textarea, [role="textbox"]', timeout=10000)

            logger.info('Inserting content...')
            page.fill('.ql-editor, .share-box-feed__textarea, [role="textbox"]', content)

            logger.info('Clicking "Post" button...')
            page.wait_for_selector('button[aria-label*="Post"], button[data-control-name="share_post"]', timeout=10000)
            page.click('button[aria-label*="Post"], button[data-control-name="share_post"]')

            logger.info('Waiting for confirmation...')
            page.wait_for_timeout(5000)

            browser.close()
            logger.info('LinkedIn post completed successfully')
            return True

    except Exception as e:
        logger.error(f'LinkedIn posting failed: {e}')
        return False


def close_browser():
    """Close the browser session (for manual cleanup)."""
    logger.info('Browser cleanup requested')
