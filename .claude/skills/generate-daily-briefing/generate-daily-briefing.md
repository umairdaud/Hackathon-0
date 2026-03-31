---
name: generate-daily-briefing
description: Generate daily briefing summary of AI Employee system activity. Review completed tasks, pending items, and system status to create a concise daily update. Use when user says "daily briefing", "generate daily briefing", or when processing a daily briefing task.
---

# Generate Daily Briefing Skill

This skill generates a daily briefing summarizing the AI Employee's activity for the day. It provides an overview of what was done and what's pending.

**Working directory:** `/mnt/d/Q4 - Updated/Hackathons/Hackathon 0/Bronze/AI_Employee_Vault`

## When to use

- When a daily briefing task appears in `Needs_Action/` (created by scheduled_tasks.py)
- When user says "daily briefing", "what did I miss", or "show me today's activity"
- When user requests a summary of system activity

## Steps to follow

### 1. Determine briefing date
- Use current date for the briefing
- Format: YYYY-MM-DD

### 2. Review completed tasks (Done/ folder)
- Use `Glob` to list all files in `Done/`
- Filter for today's files (check file timestamps or names)
- Extract:
  - Number of tasks completed today
  - Types of tasks (email, file processing, LinkedIn, etc.)
  - Key accomplishments or important items

### 3. Review pending tasks (Needs_Action/ folder)
- Use `Glob` to list all `FILE_*.md` files in `Needs_Action/`
- Count pending items
- Categorize by type if possible:
  - Email tasks
  - File tasks
  - LinkedIn tasks
  - Other tasks
- Note any high-priority items

### 4. Review awaiting approvals (Pending_Approval/ folder)
- Use `Glob` to list all files in `Pending_Approval/`
- Count approvals pending
- Note sensitive actions awaiting human review
- List approval types (email sending, LinkedIn posting, etc.)

### 5. Review in-progress plans (Plans/ folder)
- Use `Glob` to list all `PLAN_*.md` files in `Plans/`
- Count active plans
- Note any blocked or stuck plans
- Identify plans that may need attention

### 6. Check system status
- Check if watchers appear to be running (look for recent log activity)
- Review `Logs/` for any errors or warnings
- Check disk space if relevant
- Note any system alerts

### 7. Generate the briefing
Create a structured daily briefing:

```markdown
---
type: daily_briefing
date: <YYYY-MM-DD>
generated_at: <ISO-8601 timestamp>
---

# Daily Briefing - <Month Day, Year>

## Executive Summary
[Brief 1-2 sentence summary of today's activity]

---

## Completed Today
**Total:** [N] tasks completed

### Key Accomplishments
- [Accomplishment 1]
- [Accomplishment 2]
- [Accomplishment 3]

### Breakdown by Type
| Type | Count |
|------|--------|
| Email tasks | [N] |
| File processing | [N] |
| LinkedIn posts | [N] |
| Other | [N] |

---

## Pending Tasks
**Total:** [N] tasks in Needs_Action/

### High Priority
- [Task 1]
- [Task 2]

### All Pending
[Optional: brief list or note about pending items]

---

## Awaiting Approval
**Total:** [N] approvals needed

### Approvals Pending
- [Approval 1] - [type]
- [Approval 2] - [type]

---

## Active Plans
**Total:** [N] plans in progress

### Plan Status
| Plan | Status | Next Action |
|-------|--------|-------------|
| [Plan name] | [In progress/Blocked] | [Next step] |

---

## System Status

### Watchers
- Gmail Watcher: [Running/Down/Unclear]
- Filesystem Watcher: [Running/Down/Unclear]
- LinkedIn Watcher: [Running/Down/Unclear]

### Alerts
- [Any errors, warnings, or issues from logs]

### Disk Space
- Available: [if checked]

---

## Notes
[Any additional observations or recommendations]
```

### 8. Save the briefing
Save to `Done/RESULT_daily_briefing_YYYYMMDD.md`

### 9. Update Dashboard
- Update `Dashboard.md` with today's briefing summary
- Update the "Recent Activity" table
- Update stats in "Weekly Stats" section

### 10. Log the briefing
Append to `Logs/briefings.json`:
```json
{
  "RESULT_daily_briefing_YYYYMMDD.md": {
    "timestamp": "<ISO-8601 timestamp>",
    "date": "YYYY-MM-DD",
    "tasks_completed": N,
    "tasks_pending": N,
    "approvals_awaiting": N,
    "plans_active": N,
    "system_status": "healthy/has_issues"
  }
}
```

## Important rules

**DO:**
- Review Done/, Needs_Action/, Pending_Approval/, and Plans/ folders
- Generate concise, actionable briefings
- Highlight high-priority items
- Note any system issues or blockers
- Use structured format for easy reading
- Save to Done/ with clear filename
- Update Dashboard.md with briefing summary
- Log all briefings for historical tracking

**DO NOT:**
- Include excessive detail (keep it brief and scannable)
- Guess status if unclear (note "Unclear" instead)
- Create new tasks in the briefing
- Move files during review (only read them)
- Include task content verbatim (summarize instead)

## Briefing sections explained

### Executive Summary
- 1-2 sentences giving the big picture of the day

### Completed Today
- What got done today
- Focus on accomplishments, not just tasks

### Pending Tasks
- What needs attention
- Highlight high-priority items

### Awaiting Approval
- Sensitive actions waiting for human review
- This is where the user should focus

### Active Plans
- Complex tasks being worked on
- Status and next steps for each

### System Status
- Health check of the AI Employee system
- Any issues that need attention

## Example invocation

```
User: Generate today's daily briefing

Claude: [Reviews Done/ folder - 5 tasks completed]
       [Reviews Needs_Action/ - 2 pending tasks]
       [Reviews Pending_Approval/ - 1 approval needed]
       [Reviews Plans/ - 1 active plan]
       [Checks system status - all watchers running]
       [Generates structured briefing]
       [Saves to Done/RESULT_daily_briefing_20260327.md]
       [Updates Dashboard.md]
       → Daily briefing generated
```

## Notes

- This skill generates daily operational summaries
- Briefings help users stay informed about system activity
- High-priority and approval-awaiting items are highlighted
- System status is included for monitoring
- All briefings are logged for historical analysis
- Briefings should be brief and actionable, not exhaustive
