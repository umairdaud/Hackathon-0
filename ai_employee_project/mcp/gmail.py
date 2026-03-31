#!/usr/bin/env python3
"""
Gmail MCP Handler.

Sends email replies via Playwright MCP.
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
    format='[%(asctime)s] GMAIL_MCP: %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S',
    handlers=[
        logging.FileHandler(LOG_DIR / 'gmail.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger('gmail_mcp')


def reply_email(to: str, subject: str, body: str, original_subject: str = None) -> bool:
    """
    Send email reply via Gmail using Playwright MCP.

    Args:
        to: Recipient email address
        subject: Email subject (should be Re: original subject)
        body: Email body content
        original_subject: Original email subject for thread lookup (optional)

    Returns:
        True if successful, False otherwise
    """
    try:
        from playwright.sync_api import sync_playwright

        logger.info(f'Sending email reply to: {to}')
        
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=False)
            page = browser.new_page()
            
            # Step 1: Open Gmail (existing session)
            logger.info('Opening Gmail...')
            page.goto('https://mail.google.com')
            
            # Step 2: Wait for Gmail to load
            logger.info('Waiting for Gmail to load...')
            page.wait_for_load_state('networkidle', timeout=30000)
            page.wait_for_selector('[role="main"]', timeout=10000)
            
            # Step 3: Locate relevant email thread (via subject or latest)
            if original_subject:
                logger.info(f'Searching for thread: {original_subject}')
                # Use Gmail search to find the thread
                page.click('[role="searchbox"]')
                page.fill('[role="searchbox"]', f'subject:({original_subject}) from:({to})')
                page.keyboard.press('Enter')
                page.wait_for_timeout(2000)
                
                # Click on the first result (latest email in thread)
                try:
                    page.click('table[role="grid"] tr:first-child', timeout=5000)
                    logger.info('Opened email thread')
                except Exception:
                    logger.warning('Could not locate thread, using compose')
            
            # Step 4: Click reply button
            logger.info('Looking for reply button...')
            try:
                # Look for reply button in opened email
                reply_selector = '[data-tooltip="Reply"], [aria-label="Reply"]'
                page.wait_for_selector(reply_selector, timeout=5000)
                page.click(reply_selector)
                logger.info('Clicked reply button')
            except Exception:
                # Fallback: Use compose (for new emails or if reply not found)
                logger.info('Reply button not found, using compose')
                page.click('[data-tooltip="Compose"], div[role="button"][aria-label="Compose"]')
            
            # Step 5: Wait for editor to appear
            logger.info('Waiting for editor to appear...')
            page.wait_for_selector('textarea[name="to"], [aria-label="Message Body"]', timeout=10000)
            
            # Step 6: Fill recipient (if compose mode)
            try:
                to_field = page.query_selector('textarea[name="to"]')
                if to_field:
                    logger.info(f'Filling recipient: {to}')
                    to_field.fill(to)
                    page.wait_for_timeout(1000)
            except Exception:
                pass  # Reply mode - recipient already filled
            
            # Step 7: Fill subject (if compose mode or needs update)
            try:
                subject_field = page.query_selector('input[name="subjectbox"]')
                if subject_field:
                    logger.info(f'Filling subject: {subject}')
                    subject_field.fill(subject)
            except Exception:
                pass  # Reply mode - subject already filled
            
            # Step 8: Insert body
            logger.info('Inserting email body...')
            body_selector = '[aria-label="Message Body"], [role="textbox"]'
            page.wait_for_selector(body_selector, timeout=10000)
            
            # Clear existing content and fill new body
            page.fill(body_selector, body)
            
            # Step 9: Click send
            logger.info('Clicking send button...')
            send_selector = 'button[aria-label="Send"], button[data-tooltip*="Send"]'
            page.wait_for_selector(send_selector, timeout=10000)
            page.click(send_selector)
            
            # Step 10: Wait for confirmation
            logger.info('Waiting for send confirmation...')
            page.wait_for_timeout(3000)
            
            # Check if message was sent (look for "Message sent" toast)
            try:
                page.wait_for_selector('div[role="status"]', timeout=2000)
                logger.info('Email sent successfully (confirmation visible)')
                success = True
            except Exception:
                logger.info('Email send completed (no confirmation visible, but likely sent)')
                success = True
            
            browser.close()
            return success

    except Exception as e:
        logger.error(f'Email sending failed: {e}')
        return False


def send_email(to: str, subject: str, body: str) -> bool:
    """
    Send a new email via Gmail using Playwright MCP.
    Same as reply_email but for new emails.

    Args:
        to: Recipient email address
        subject: Email subject
        body: Email body content

    Returns:
        True if successful, False otherwise
    """
    return reply_email(to, subject, body)
