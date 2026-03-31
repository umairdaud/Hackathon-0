---
name: dashboard-updater
description: Update Dashboard.md after processing tasks. Keeps real-time status view accurate. Includes CEO Briefing section with business metrics. Use at the end of every processing session, after all tasks in Needs_Action/ have been handled. Reads Company_Handbook.md for briefing rules.
---

# Skill: Dashboard Updater

This skill updates the dashboard following Silver Tier requirements with CEO Briefing, business metrics tracking, and real-time status.

**Working directory:** Uses `AI_EMPLOYEE_VAULT` environment variable or defaults to current working directory.

## When to Use
- After processing all tasks in a session
- Always the last action before stopping
- After calling logger skill for all completed tasks
- When generating CEO Briefing (daily/weekly)

## What to Do

### 1. Count Files in Each Folder
Use `Glob` to count visible files (not hidden files starting with `.`):

| Folder | Purpose |
|---------|----------|
| Needs_Action/ | Tasks waiting to be processed |
| Plans/ | Plan files created |
| Pending_Approval/ | Approvals waiting for human |
| Approved/ | Approved but not yet executed |
| Done/ | Completed tasks |
| Rejected/ | Rejected approval requests |

### 2. Read Activity Log
- Read recent entries from Logs/activity.md or Logs/YYYY-MM-DD.json
- Extract actions performed in this session
- Count by task type and category

### 3. Read Company Handbook
- Read AI_Employee_Vault/Company_Handbook.md
- Extract current mode (Bronze/Silver/Gold)
- Extract business goals and metrics to track
- Note any specific briefing requirements

### 4. Calculate Business Metrics

#### Task Metrics
```python
# Count by category
tasks_by_category = {
    "SIMPLE": count_simple,
    "COMPLEX": count_complex,
    "SENSITIVE": count_sensitive,
    "APPROVAL_EXECUTION": count_approval_exec,
    "PLAN_EXECUTION": count_plan_exec,
    "SCHEDULED_TASK": count_scheduled
}

# Count by source
tasks_by_source = {
    "gmail": count_gmail,
    "linkedin": count_linkedin,
    "filesystem": count_filesystem,
    "scheduler": count_scheduler
}
```

#### Approval Metrics
```python
approval_metrics = {
    "pending": count_pending_approval,
    "approved_today": count_approved_today,
    "rejected_today": count_rejected_today,
    "avg_response_time_hours": calculate_avg_response_time()
}
```

#### Time Metrics
```python
time_metrics = {
    "session_start": <timestamp>,
    "session_end": <timestamp>,
    "session_duration_minutes": <calculated>,
    "avg_task_time_minutes": <calculated>,
    "total_time_logged_minutes": <from logs>
}
```

### 5. Generate CEO Briefing

Based on Company_Handbook.md and business goals:

#### Briefing Sections

```markdown
## CEO Briefing

### Executive Summary
<brief overview of session activity and key outcomes>

### Business Metrics

| Metric | Value | Target | Status |
|--------|-------|--------|--------|
| Tasks Completed | <count> | <from handbook> | <on track / behind / ahead> |
| Approval Response Rate | <% approved> | > 80% | <status> |
| Average Task Time | <min> | <target> | <status> |

### Task Breakdown

#### By Complexity
| Type | Count | Percentage |
|------|-------|------------|
| SIMPLE | <count> | <%> |
| COMPLEX | <count> | <%> |
| SENSITIVE | <count> | <%> |

#### By Source
| Source | Count | Percentage |
|--------|-------|------------|
| Gmail | <count> | <%> |
| LinkedIn | <count> | <%> |
| Filesystem | <count> | <%> |
| Scheduler | <count> | <%> |

### Completed Tasks Summary
<list of top 3-5 tasks completed this session>

### Pending Approvals Alert
<list of approvals waiting > 12 hours, or "No pending approvals">

### Bottlenecks Identified
<any tasks that took significantly longer than expected>

### Proactive Suggestions
<any improvements noticed or optimizations to suggest>

### Next Actions
<specific next steps based on current state>
```

### 6. Update Dashboard.md

Update Dashboard.md in place with new structure:

```yaml
---
last_updated: <YYYY-MM-DD HH:MM UTC>
system_version: 0.2-silver
status: active
session_duration: <minutes>
---

# AI Employee Dashboard

> Automatically maintained. Do not edit manually.
> Current Mode: <Silver>

---

## System Status

| Item | Value |
|------|-------|
| Last Updated | <timestamp> |
| Session Duration | <minutes> |
| Needs Action | <count> |
| Plans Created | <count> |
| Pending Approval | <count> |
| Approved Today | <count> |
| Completed Today | <count> |
| Rejected Today | <count> |

---

## CEO Briefing

### Executive Summary
<summary>

### Business Metrics

| Metric | Value | Target | Status |
|--------|-------|--------|--------|
| Tasks Completed | <count> | <target> | <status> |
| Approval Rate | <%> | >80% | <status> |
| Avg Task Time | <min> | <target> | <status> |
| Email Tasks | <count> | - | - |
| LinkedIn Tasks | <count> | - | - |

### Task Breakdown

**By Complexity:**
| Type | Count | % |
|------|-------|---|
| SIMPLE | <count> | <%> |
| COMPLEX | <count> | <%> |
| SENSITIVE | <count> | <%> |

**By Source:**
| Source | Count | % |
|--------|-------|---|
| Gmail | <count> | <%> |
| LinkedIn | <count> | <%> |
| Filesystem | <count> | <%> |
| Scheduler | <count> | <%> |

### Recent Accomplishments
<list of 3-5 key tasks completed>

### Pending Approvals Alert
<list of approvals waiting > 12 hours>

### Issues & Bottlenecks
<any problems or delays identified>

### Proactive Suggestions
<any improvements noticed>

---

## Recent Activity

| Time | Action | Type | Details |
|------|--------|------|---------|
| <time> | <action> | <category> | <details> |
| <time> | <action> | <category> | <details> |

---

## Alerts

<list any pending approvals waiting > 24 hours, system issues, or "No alerts.">

---

## Weekly Stats

| Metric | This Week | Last Week | Change |
|--------|-----------|-----------|--------|
| Tasks Completed | <count> | <count> | <+/- %> |
| Approvals Pending | <count> | <count> | <+/- %> |
| Avg Task Time | <min> | <min> | %+/- %> |
| Email Tasks | <count> | <count> | %+/- %> |
| LinkedIn Posts | <count> | <count> | %+/- %> |

---

*AI Employee v0.2 — Silver Tier*
*Last CEO Briefing: <timestamp>*
```

## Output Format Rules

### Timestamps
- Use UTC timezone
- Format: `YYYY-MM-DD HH:MM UTC`
- Update `last_updated` to current time

### Counts
- Use actual counts from file system (no guessing)
- Only count visible files (not hidden `.` files)
- Refresh counts each time skill runs

### Recent Activity
- Show last 5-10 actions only
- Include action type for categorization
- Most recent at top

### CEO Briefing
- Update every session (or daily minimum)
- Track metrics from Company_Handbook.md goals
- Include business-relevant insights
- Flag approvals waiting > 12 hours
- Identify patterns or issues proactively

## Quality Rules

- **Never** delete existing Dashboard.md content — update in place
- **Never** make up counts — count actual files
- **Never** update mid-session — only after all tasks are processed
- **Always** use real current timestamp for last_updated
- **Always** include CEO Briefing in Silver mode
- **Always** calculate metrics from actual log data
- **Always** show comparison to targets from Company_Handbook.md

## Business Metrics to Track

Based on Company_Handbook.md business goals:

### Productivity Metrics
- Tasks completed per session/day
- Average task completion time
- Plan-to-execution ratio
- Approval response time

### Quality Metrics
- Task success rate
- Approval rate (approved / total)
- Rejection reasons analysis
- Error rate

### Source-Specific Metrics
- Email tasks processed
- LinkedIn posts created/approved
- File operations performed
- Scheduled tasks executed

### Financial Metrics (if applicable)
- Revenue tracked (from Business_Goals.md)
- Cost flags (unusual expenses)
- Payment approvals pending

## Never

- Never delete existing Dashboard.md content
- Never make up counts
- Never update mid-session
- Never skip CEO Briefing in Silver mode
- Never guess at metrics — calculate from real data

## Integration Notes

**Works with:**
- Company_Handbook.md (reads business goals and mode)
- Logger skill (reads activity logs)
- silver-vault-processor (called after processing tasks)
- File system (counts actual files)

**Enables:**
- CEO Briefing generation
- Business metrics tracking
- Silver tier dashboard features
- Real-time status monitoring

## Reference

- Building Autonomous FTEs in 2026.md: Section 4 (Business Handover - CEO Briefing)
- Building Autonomous FTEs in 2026.md: Section 6.3 (Audit Logging)
- Company_Handbook.md: Active mode and business goals
- silver-vault-processor/SKILL.md: Workflow pattern

## CEO Briefing Template (Reference)

```markdown
# Monday Morning CEO Briefing

## Executive Summary
Strong session with X tasks completed. Approval response rate at Y%. One bottleneck identified with task Z.

## Business Metrics

| Metric | Value | Target | Status |
|--------|-------|--------|--------|
| Tasks Completed | 8 | 10 | 🟡 On track |
| Approval Rate | 85% | > 80% | 🟢 Good |
| Avg Task Time | 4.2 min | 5 min | 🟢 Good |

## Completed Tasks Summary
1. LinkedIn post drafted for client A
2. Email response sent to team lead
3. File organization task completed
4. Weekly report generated
5. System health check passed

## Pending Approvals Alert
2 approvals waiting:
- LinkedIn post approval (waiting 18 hours) ⚠️
- Email send approval (waiting 2 hours)

## Bottlenecks Identified
| Task | Expected | Actual | Delay |
|------|----------|--------|-------|
| Email draft for client B | 10 min | 25 min | +15 min |

## Proactive Suggestions
### Productivity
- Email drafting tasks taking longer than average. Consider creating templates for common responses.

### Cost Optimization
- Noticed 3 unused software licenses in last month. Consider reviewing subscriptions.

### Next Actions
1. Review pending LinkedIn post approval
2. Update client templates for faster email responses
3. Schedule weekly audit for Friday
```
