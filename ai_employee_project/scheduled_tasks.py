#!/usr/bin/env python3
"""
Scheduled tasks for AI Employee.
Runs via cron to trigger autonomous operations.
"""

import os
import sys
import logging
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

VAULT_PATH = Path(os.getenv('VAULT_PATH'))
LOG_DIR = VAULT_PATH / 'Logs'
LOG_DIR.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format='[%(asctime)s] CRON_WATCHER: %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S',
    handlers=[
        logging.FileHandler(LOG_DIR / 'cron.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger('cron_watcher')

def create_daily_briefing():
    """Create a daily briefing task."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    task_file = VAULT_PATH / 'Needs_Action' / f'FILE_daily_briefing_{timestamp}.md'

    content = f'''---
type: file_task
source: scheduler
priority: normal
original_name: daily_briefing_{timestamp}.md
original_path: scheduler
created: {datetime.now().isoformat()}
status: needs_action
---

# Task Description

Generate a daily briefing summarizing:
1. Tasks completed yesterday (check Done/ folder)
2. Current tasks in progress (check Needs_Action/ folder)
3. Pending approvals (check Pending_Approval/ folder)
4. System status (check if watchers are running)
'''

    task_file.write_text(content)
    logger.info(f"SUCCESS: Created daily_briefing task: {task_file.name}")

def create_weekly_audit():
    """Create a weekly business audit task."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    task_file = VAULT_PATH / 'Needs_Action' / f'FILE_weekly_audit_{timestamp}.md'

    content = f'''---
type: file_task
source: scheduler
priority: high
original_name: weekly_audit_{timestamp}.md
original_path: scheduler
created: {datetime.now().isoformat()}
status: needs_action
---

# Task Description

Perform comprehensive weekly business audit and generate CEO Briefing.

Review:
1. Business Goals (Business_Goals.md)
2. Completed tasks from past week (Done/ folder)
3. Pending tasks and bottlenecks (Needs_Action/, Plans/)
4. Revenue and transactions (if accounting data available)

Generate a Monday Morning CEO Briefing highlighting:
- Revenue earned this week
- Bottlenecks identified
- Proactive suggestions for optimization
- Upcoming deadlines
'''

    task_file.write_text(content)
    logger.info(f"SUCCESS: Created weekly_audit task: {task_file.name}")

def create_health_check():
    """Create a system health check task."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    task_file = VAULT_PATH / 'Needs_Action' / f'FILE_health_check_{timestamp}.md'

    content = f'''---
type: file_task
source: scheduler
priority: normal
original_name: health_check_{timestamp}.md
original_path: scheduler
created: {datetime.now().isoformat()}
status: needs_action
---

# Task Description

Check health of AI Employee system components.

Verify:
1. Gmail watcher is running (check PID)
2. File system watcher is running
3. All watchers are responsive (check log timestamps)
4. Disk space available
5. No critical errors in logs
'''

    task_file.write_text(content)
    logger.info(f"SUCCESS: Created health_check task: {task_file.name}")

def main():
    """Main entry point for scheduled tasks."""
    logger.info(f"START: Cron watcher invoked")

    if len(sys.argv) < 2:
        logger.error(f"ERROR: Missing task_type argument")
        logger.error(f"Usage: python scheduled_tasks.py <task_type>")
        logger.error(f"Task types: daily_briefing, weekly_audit, health_check")
        sys.exit(1)

    task_type = sys.argv[1]
    logger.info(f"TRIGGER: Executing task type: {task_type}")

    try:
        if task_type == "daily_briefing":
            create_daily_briefing()
        elif task_type == "weekly_audit":
            create_weekly_audit()
        elif task_type == "health_check":
            create_health_check()
        else:
            logger.error(f"FAILURE: Unknown task type: {task_type}")
            sys.exit(1)

        logger.info(f"COMPLETE: Task {task_type} finished successfully")
    except FileNotFoundError as e:
        logger.error(f"FAILURE: VAULT_PATH not found: {e}")
        sys.exit(1)
    except Exception as e:
        logger.error(f"FAILURE: Task {task_type} failed with error: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()
