---
name: check-system-health
description: Check if AI Employee system components are healthy and running. Verify watchers, check disk space, review logs for errors, and generate health report. Use when user says "health check", "system status", "check if everything is running", or when processing a health check task.
---

# Check System Health Skill

This skill monitors the health of the AI Employee system, ensuring all components are operational and identifying issues before they become problems.

**Working directory:** `/mnt/d/Q4 - Updated/Hackathons/Hackathon 0/Bronze/AI_Employee_Vault`

## When to use

- When a health check task appears in `Needs_Action/` (created by scheduled_tasks.py)
- When user says "health check", "system status", or "is everything running?"
- When troubleshooting system issues
- Before deploying or making system changes

## Steps to follow

### 1. Define health check context
- Timestamp: Current time in ISO-8601 format
- Duration period to check (e.g., "last 2 hours" or "last 24 hours")

### 2. Check watcher processes
Look for evidence that watchers are running:

**Method A: Check PID files (if .pids/ folder exists)**
- Use `Glob` to list files in `.pids/`
- Each file should contain a PID number
- Verify if those PIDs are running processes

**Method B: Check log timestamps**
- Use `Glob` to list log files
- Check modification times of recent logs
- If logs are recent (within check interval), watcher is likely running

**Method C: Check process list**
- Look for Python processes running watcher scripts
- Search for: `gmail_watcher.py`, `filesystem_watcher.py`, `linkedin_watcher.py`

**Assess each watcher:**
```markdown
| Watcher | Status | Last Log | Notes |
|----------|--------|-----------|-------|
| Gmail Watcher | Running/Down/Unclear | <timestamp> | <notes> |
| Filesystem Watcher | Running/Down/Unclear | <timestamp> | <notes> |
| LinkedIn Watcher | Running/Down/Unclear | <timestamp> | <notes> |
```

### 3. Check log files for errors
- Use `Glob` to find log files in `Logs/`
- Scan for error patterns:
  - `ERROR`, `Exception`, `Fatal`, `Failed`
  - Connection errors, timeouts, authentication failures

**Extract:**
- Number of errors in the check period
- Most common error types
- Most recent error (if any)

### 4. Check disk space
- Get available disk space for the vault directory
- **Check:** At least 5GB free recommended

```markdown
### Disk Space
| Location | Available | Used | Status |
|----------|-----------|-------|--------|
| Vault | [GB] | [GB] | [OK/WARNING/CRITICAL] |
| Logs | [GB] | [GB] | [OK/WARNING/CRITICAL] |
```

**Thresholds:**
- OK: > 10GB available
- WARNING: 5-10GB available
- CRITICAL: < 5GB available

### 5. Check vault folders
Verify all required folders exist:

```markdown
### Folder Structure
| Folder | Status | File Count |
|--------|--------|------------|
| Inbox/ | Exists/Missing | [N] |
| Needs_Action/ | Exists/Missing | [N] |
| Done/ | Exists/Missing | [N] |
| Plans/ | Exists/Missing | [N] |
| Pending_Approval/ | Exists/Missing | [N] |
| Approved/ | Exists/Missing | [N] |
| Rejected/ | Exists/Missing | [N] |
| Logs/ | Exists/Missing | [N] |
```

### 6. Check for stuck items
Look for items that may be blocked:

**Needs_Action/** - Old pending tasks**
- Find `FILE_*.md` files older than 24 hours
- Count these "stuck" tasks

**Plans/** - Stuck plans**
- Find `PLAN_*.md` files that haven't been updated
- Note plans marked as "BLOCKED"

**Pending_Approval/** - Old approvals**
- Find approval files pending longer than expected (e.g., 48+ hours)
- Count these

### 7. Check MCP servers (if configured)
- Check `.mcp.json` for configured servers
- Try to verify if MCP servers are responsive
- Note any MCP connection issues

### 8. Generate health report
Create comprehensive health report:

```markdown
---
type: health_check
timestamp: <ISO-8601 timestamp>
status: <overall_status>
---

# AI Employee System Health Check

**Time:** <ISO-8601 timestamp>
**Check Period:** Last [X] hours

---

## Overall Status

[HEALTHY / DEGRADED / CRITICAL]

[1-2 sentence summary of overall system health]

---

## Watcher Status

| Watcher | Status | Last Activity | Notes |
|----------|--------|---------------|-------|
| Gmail Watcher | [Running/Down/Unclear] | [<time ago>] | [notes] |
| Filesystem Watcher | [Running/Down/Unclear] | [<time ago>] | [notes] |
| LinkedIn Watcher | [Running/Down/Unclear] | [<time ago>] | [notes] |

### Watcher Summary
- [N] of [M] watchers running
- [N] watchers may be down
- [Recommendation if any down]

---

## Error Analysis

### Errors Found
- [N] errors in last [X] hours

### Most Common Errors
1. [Error type 1] - [N] occurrences
2. [Error type 2] - [N] occurrences
3. [Error type 3] - [N] occurrences

### Most Recent Error
[If any: Error message from most recent log entry]

---

## Resource Status

### Disk Space
| Location | Available | Status |
|----------|-----------|--------|
| Vault | [X] GB | [OK/WARNING/CRITICAL] |
| Logs | [X] GB | [OK/WARNING/CRITICAL] |

### Folder Status
All required folders exist: [Yes/No]

| Issue | Status |
|-------|--------|
| Missing folders | [List of missing folders if any] |
| Permission issues | [Yes/No] |

---

## Stuck Items Check

### Old Pending Tasks
- [N] tasks in Needs_Action/ older than 24 hours
- Recommendation: [Action if any]

### Stuck Plans
- [N] plans marked as BLOCKED
- Recommendation: [Action if any]

### Awaiting Approvals
- [N] approvals pending longer than 48 hours
- Recommendation: [Action if any]

---

## MCP Server Status

| MCP Server | Status | Notes |
|-------------|--------|-------|
| [Server 1] | [Running/Down/Unclear] | [notes] |
| [Server 2] | [Running/Down/Unclear] | [notes] |

---

## Alerts & Recommendations

### Immediate Actions Required
⚠️ [Any critical issue requiring immediate attention]

### Recommendations
1. [Recommendation 1]
2. [Recommendation 2]
3. [Recommendation 3]

---

## System Health Score

| Component | Score | Weight | Weighted Score |
|-----------|-------|--------|---------------|
| Watchers | [1-10] | 30% | [X] |
| Error Rate | [1-10] | 25% | [X] |
| Resources | [1-10] | 20% | [X] |
| Response Time | [1-10] | 15% | [X] |
| Stability | [1-10] | 10% | [X] |
| **TOTAL** | | | **[X/100]** |

**Grade:** [A/B/C/D/F]

---

*Health Check Generated by AI Employee*
```

### 9. Save health report
Save to `Done/RESULT_health_check_YYYYMMDD_HHMMSS.md`

### 10. Create alerts if needed
If any critical issues found:
- Create alert file in `Needs_Action/FILE_health_alert_*.md` with details
- This will trigger review workflow

### 11. Log health check
Append to `Logs/health_checks.json`:
```json
{
  "RESULT_health_check_*.md": {
    "timestamp": "<ISO-8601 timestamp>",
    "overall_status": "HEALTHY/DEGRADED/CRITICAL",
    "watchers_running": N,
    "watchers_down": N,
    "errors_found": N,
    "disk_available_gb": X,
    "health_score": X,
    "grade": "A/B/C/D/F"
  }
}
```

### 12. Update Dashboard if critical
If overall status is DEGRADED or CRITICAL:
- Update Dashboard.md Alerts section
- Include summary of health issues

## Important rules

**DO:**
- Check all watcher processes systematically
- Review logs for errors and patterns
- Verify disk space availability
- Check for stuck items in all workflow folders
- Generate comprehensive health report with scores
- Create alerts for critical issues
- Log all health checks for historical tracking
- Update Dashboard if status is not healthy
- Provide actionable recommendations

**DO NOT:**
- Guess watcher status without evidence
- Ignore errors or warnings in logs
- Skip checking any component
- Generate fake health data
- Mark system as healthy when issues exist
- Create health checks without actually checking

## Health status definitions

**HEALTHY:**
- All watchers running
- No errors in last check period
- Adequate disk space (> 10GB)
- No stuck items
- Health score: 90-100

**DEGRADED:**
- At least 1 watcher down
- Some errors but system functional
- Low disk space (5-10GB)
- Some stuck items
- Health score: 70-89

**CRITICAL:**
- Multiple watchers down
- Frequent errors
- Very low disk space (< 5GB)
- Many stuck items
- System not functional
- Health score: < 70

## Health scoring guide

| Score Range | Grade | Description |
|-------------|--------|-------------|
| 90-100 | A | Excellent - all components healthy |
| 80-89 | B | Good - minor issues |
| 70-79 | C | Fair - some problems |
| 60-69 | D | Poor - significant issues |
| 0-59 | F | Critical - system not functional |

## Example invocation

```
User: Run a system health check

Claude: [Checks watcher processes - 2 running, 1 down]
       [Reviews logs - 3 errors found in last 24 hours]
       [Checks disk space - 8GB available]
       [Checks for stuck items - 2 approvals pending >48h]
       [Calculates health score - 75/100]
       [Generates comprehensive health report]
       [Creates alert for down LinkedIn watcher]
       [Saves to Done/RESULT_health_check_20260327_143000.md]
       [Logs to health_checks.json]
       [Updates Dashboard with CRITICAL status alert]
       → Health check complete, 1 alert created
```

## Notes

- This skill enables proactive system monitoring
- Health checks catch issues before they become critical
- Scoring provides quick health assessment
- Recommendations are actionable
- All health checks are logged for trend analysis
- Critical issues trigger alerts for immediate attention
- Regular health checks are key to maintaining system reliability
