---
name: logger
description: Append audit log entries to Logs/YYYY-MM-DD.json after every action taken. Use after completing, planning, or creating an approval for any task. Uses JSON format with 90-day retention as per security requirements (Section 6.3). Keeps the audit trail accurate and reviewable.
---

# Skill: Logger

## When to Use

After every task action:
- After writing a RESULT_ file to Done/
- After writing a PLAN_ file to Plans/
- After writing an APPROVAL_ file to Pending_Approval/
- After executing an approved action via MCP
- After rejecting an action
- After any error or failure
- After any retry attempt

## Security Requirements (Section 6.3)

**MANDATORY Format:** JSON (not Markdown)
**RETENTION:** 90 days minimum
**TIMESTAMP FORMAT:** ISO 8601 (YYYY-MM-DDTHH:MM:SSZ)

## What to Do

### Step 1: Identify What Just Happened
Determine the action type, files involved, and outcome.

### Step 2: Determine Log File Path

**Daily rotation:**
- Use current date: `Logs/YYYY-MM-DD.json`
- Example: `Logs/2026-03-27.json`

**If date file doesn't exist:**
- Create new file with empty JSON array: `[]`
- Log file location

### Step 3: Create Log Entry

**Required fields (all mandatory per Section 6.3):**

```json
{
  "timestamp": "2026-03-27T15:30:00Z",
  "action_type": "email_send",
  "actor": "claude_code",
  "target": "client@example.com",
  "parameters": {
    "subject": "Invoice #123",
    "attachments": ["/path/to/invoice.pdf"]
  },
  "approval_status": "approved",
  "approved_by": "human",
  "result": "success",
  "error": null
}
```

**Field descriptions:**

| Field | Type | Description |
|-------|------|-------------|
| timestamp | string | ISO 8601 format, current UTC time |
| action_type | string | Type of action (see Action Types below) |
| actor | string | Who performed the action (claude_code, human, system) |
| target | string | What the action targeted (email, file path, URL, etc.) |
| parameters | object | Additional details about the action |
| approval_status | string | approved, pending, rejected, not_applicable |
| approved_by | string | human, auto, n/a, or specific identifier |
| result | string | success, failed, error |
| error | string|null | Error details if result=failed, otherwise null |

### Step 4: Append to Daily Log

**Process:**
1. Read existing JSON array from daily log file
2. Append new entry to array
3. Write entire array back to file
4. Do NOT modify existing entries

### Step 5: Apply 90-Day Retention

**Process:**
1. List all files in Logs/ directory
2. For each file:
   - Extract date from filename (YYYY-MM-DD.json)
   - Calculate age in days
   - If age > 90 days: Delete file
3. Log retention actions (deletions)

## Action Types

Use these exact values for `action_type`:

| Action Type | When to Use | Example |
|------------|--------------|---------|
| `task_completed` | SIMPLE task processed, RESULT_ written | Explanation task finished |
| `plan_created` | COMPLEX task, PLAN_ written | Planning document created |
| `approval_created` | SENSITIVE task, APPROVAL_ written | Approval request created |
| `action_executed` | Approved action executed via MCP | Email sent, post published |
| `action_rejected` | Rejected action, task moved to Done | Human declined approval |
| `action_failed` | Execution failed with error | MCP call failed, permission denied |
| `task_skipped` | Task unclear or empty | No action taken |
| `retry_attempted` | Failed action being retried | Exponential backoff |
| `rotation_applied` | Old log file deleted (>90 days) | Retention policy |

## Approval Status Values

Use these exact values for `approval_status`:

| Status | When to Use |
|--------|--------------|
| `approved` | Action was explicitly approved by human |
| `pending` | Approval request created, waiting for human |
| `rejected` | Approval request denied by human |
| `not_applicable` | Action doesn't require approval |
| `auto_approved` | Low-risk action auto-approved in DEV_MODE |

## Result Values

Use these exact values for `result`:

| Status | When to Use |
|--------|--------------|
| `success` | Action completed successfully |
| `failed` | Action failed, retry possible |
| `error` | Error occurred, system issue |
| `partial` | Partial success, some steps failed |

## Examples

### Example 1: Simple Task Completion
```json
{
  "timestamp": "2026-03-27T14:32:00Z",
  "action_type": "task_completed",
  "actor": "claude_code",
  "target": "FILE_email_abc123.md",
  "parameters": {
    "task_type": "SIMPLE",
    "output_file": "Done/RESULT_email_abc123.md"
  },
  "approval_status": "not_applicable",
  "approved_by": "n/a",
  "result": "success",
  "error": null
}
```

### Example 2: Approval Created
```json
{
  "timestamp": "2026-03-27T14:35:00Z",
  "action_type": "approval_created",
  "actor": "claude_code",
  "target": "FILE_linkedin_20260327.md",
  "parameters": {
    "task_type": "SENSITIVE",
    "output_file": "Pending_Approval/APPROVAL_20260327_143500.md",
    "platform": "LinkedIn"
  },
  "approval_status": "pending",
  "approved_by": "n/a",
  "result": "success",
  "error": null
}
```

### Example 3: Executed Action
```json
{
  "timestamp": "2026-03-27T15:01:00Z",
  "action_type": "action_executed",
  "actor": "claude_code",
  "target": "https://linkedin.com/feed",
  "parameters": {
    "action": "post",
    "platform": "LinkedIn",
    "post_id": "urn:li:activity:123456789"
  },
  "approval_status": "approved",
  "approved_by": "human",
  "result": "success",
  "error": null
}
```

### Example 4: Error with Retry
```json
{
  "timestamp": "2026-03-27T15:10:00Z",
  "action_type": "action_failed",
  "actor": "claude_code",
  "target": "Gmail API",
  "parameters": {
    "action": "send_email",
    "error_code": "AUTHENTICATION_FAILED"
  },
  "approval_status": "not_applicable",
  "approved_by": "n/a",
  "result": "failed",
  "error": "Authentication failed, retrying with fresh token"
}
```

### Example 5: Rotation Applied
```json
{
  "timestamp": "2026-03-27T23:59:59Z",
  "action_type": "rotation_applied",
  "actor": "claude_code",
  "target": "Logs/2025-12-28.json",
  "parameters": {
    "age_days": 90,
    "reason": "90-day retention policy"
  },
  "approval_status": "not_applicable",
  "approved_by": "n/a",
  "result": "success",
  "error": null
}
```

## DEV_MODE Considerations

**If `AI_EMPLOYEE_DEV_MODE=true`:**

1. Flag all entries with `dev_mode: true`
2. For external actions (email, LinkedIn, etc.):
   - Use `result: "success"` (log as if successful)
   - Add `dry_run: true` to parameters
   - Note that action was NOT actually executed

Example DEV_MODE entry:
```json
{
  "timestamp": "2026-03-27T15:30:00Z",
  "action_type": "action_executed",
  "actor": "claude_code",
  "target": "client@example.com",
  "parameters": {
    "action": "email_send",
    "dry_run": true,
    "dev_mode": true
  },
  "approval_status": "not_applicable",
  "approved_by": "n/a",
  "result": "success",
  "error": null
}
```

## Error Logging

**For any error or failure:**

1. Always set `result: "failed"` or `"error"`
2. Populate `error` field with:
   - Error message
   - Error code (if applicable)
   - Stack trace (if critical)
3. Include `parameters` with context about what failed

## Rules

**MANDATORY:**
- Use JSON format only (NOT Markdown) — Section 6.3 requirement
- Use ISO 8601 timestamps
- Append only, never overwrite existing entries
- Include ALL required fields for every entry
- Apply 90-day retention policy
- Create daily log files: Logs/YYYY-MM-DD.json

**NEVER:**
- Use Markdown format
- Write to activity.md (use YYYY-MM-DD.json instead)
- Skip logging any action
- Delete entries less than 90 days old
- Modify existing log entries

## File Creation

**If Logs/ directory doesn't exist:**
1. Create `Logs/` directory
2. Create first daily log file with empty array: `[]`

**If daily log file doesn't exist:**
1. Create file with empty JSON array: `[]`
2. Append first entry

## Reference

- Building Autonomous FTEs in 2026.md: Section 6.3 (Audit Logging)
- Building Autonomous FTEs in 2026.md: Section 6.3 (Required log format)
- Building Autonomous FTEs in 2026.md: Section 6.3 (90-day retention)
