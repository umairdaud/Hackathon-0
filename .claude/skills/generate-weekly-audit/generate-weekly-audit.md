---
name: generate-weekly-audit
description: Generate Monday Morning CEO Briefing - the standout feature of the hackathon. Review Business_Goals.md, completed tasks, revenue, and bottlenecks to create a comprehensive weekly business audit. Use when user says "weekly audit", "CEO briefing", "Monday briefing", or when processing a weekly audit task.
---

# Generate Weekly Audit / CEO Briefing Skill

This skill generates the Monday Morning CEO Briefing - the standout feature that transforms the AI from a reactive tool into a proactive business partner.

**Working directory:** `/mnt/d/Q4 - Updated/Hackathons/Hackathon 0/Bronze/AI_Employee_Vault`

## When to use

- When a weekly audit task appears in `Needs_Action/` (created by scheduled_tasks.py on Sundays)
- When user says "weekly audit", "CEO briefing", or "Monday briefing"
- When user requests a comprehensive business review

## Steps to follow

### 1. Determine reporting period
- Weekly audit typically covers: Sunday to Saturday of previous week
- Report date: Monday of the current week
- Format: YYYY-MM-DD (the Monday date)

### 2. Read Business_Goals.md
- Look for monthly revenue targets
- Key metrics to track
- Alert thresholds
- Active projects with deadlines
- Subscription audit rules

**Extract:**
- Monthly revenue target
- Current MTD (Month-To-Date) revenue
- Active projects and their due dates
- Metrics being tracked (e.g., client response time, payment rate, software costs)

### 3. Review completed tasks (Done/ folder)
- Use `Glob` to list all files in `Done/`
- Filter for files from the reporting week
- Count completed tasks
- Identify task types:
  - Client work
  - Administrative
  - Marketing (LinkedIn posts, etc.)
  - Other

**Look for bottlenecks:**
- Tasks that took longer than expected
- Tasks that were blocked or delayed
- Tasks that needed replanning
- Any recurring issues

### 4. Review pending and ongoing work
- Check `Needs_Action/` for items still pending
- Check `Plans/` for active complex tasks
- Check `Pending_Approval/` for blocked sensitive actions
- Note what's carried over to the new week

### 5. Analyze revenue (if available)
- Look for accounting data or transaction logs
- If `Accounting/` folder exists, review current month transactions
- Calculate revenue earned during the week
- Compare to weekly portion of monthly target

**Note:** If no revenue data is available, note this limitation.

### 6. Generate the CEO Briefing
Create the Monday Morning CEO Briefing in standard format:

```markdown
---
type: ceo_briefing
reporting_period: <YYYY-MM-DD to YYYY-MM-DD>
generated: <ISO-8601 timestamp>
status: weekly
---

# Monday Morning CEO Briefing

**Date:** <Month Day, Year>
**Period:** Previous Week (<Start Date> to <End Date>)

---

## Executive Summary
[1-2 sentence summary of the week - strong/challenging/mixed, key highlight]

---

## Revenue

### This Week
**Amount:** $[amount]
**Trend:** [On track/Ahead/Behind]
**Notes:** [Any revenue notes]

### Month-to-Date (MTD)
**Amount:** $[amount]
**Target:** $[target]
**Progress:** [X%]

| Metric | This Week | MTD | Target |
|--------|-----------|------|--------|
| Revenue | $[weekly] | $[mtd] | $[target] |
| % of Target | [X%] | [X%] | 100% |

**Trend Assessment:** [On track / Needs attention / Behind schedule]

---

## Completed Tasks

**Total:** [N] tasks completed this week

### By Category
| Category | Count | % of Total |
|----------|-------|-------------|
| Client Work | [N] | [X%] |
| Administrative | [N] | [X%] |
| Marketing (LinkedIn/Social) | [N] | [X%] |
| Development | [N] | [X%] |
| Other | [N] | [X%] |

### Key Accomplishments
- [Accomplishment 1 - client delivered, milestone hit, etc.]
- [Accomplishment 2]
- [Accomplishment 3]

---

## Bottlenecks

| Task | Expected | Actual | Delay | Root Cause |
|------|----------|--------|-------------|
| [Task name] | [X days] | [Y days] | +[Z days] | [Why it was delayed] |
| [Task name] | [X days] | [Y days] | +[Z days] | [Why it was delayed] |

### Summary
[Number of tasks] bottlenecks identified this week.
[Most common cause if any].
[Recommendation for improvement].

---

## Proactive Suggestions

### Cost Optimization
**Review Needed:**

| Subscription/Tool | Last Used | Monthly Cost | Action |
|------------------|-----------|--------------|--------|
| [Tool 1] | [date] | $[cost] | [ACTION: Cancel/Downgrade/Keep] |
| [Tool 2] | [date] | $[cost] | [ACTION: Cancel/Downgrade/Keep] |
| [Tool 3] | [date] | $[cost] | [ACTION: Cancel/Downgrade/Keep] |

**Rules from Business_Goals.md (Section: Subscription Audit):**
- Flag for review if: No login in 30 days
- Flag for review if: Cost increased > 20%
- Flag for review if: Duplicate functionality with another tool

**Recommendation:** [Summary of optimization opportunities]

---

## Active Projects

| Project | Due Date | Budget | Status | Next Milestone |
|---------|-----------|--------|--------|----------------|
| [Project 1] | [Date] | $[amount] | [On track/At risk/Delayed] | [Milestone] |
| [Project 2] | [Date] | $[amount] | [On track/At risk/Delayed] | [Milestone] |

---

## Pending Items Carried Over

### High Priority
- [Item 1] - [deadline if any]
- [Item 2] - [deadline if any]

### Approvals Awaited
- [Approval 1] - [type] - [how long pending]
- [Approval 2] - [type] - [how long pending]

### Active Plans
- [Plan 1] - [status]
- [Plan 2] - [status]

---

## Upcoming Deadlines

### This Week
- [Deadline 1] - [Day]
- [Deadline 2] - [Day]

### This Month
- [Deadline 3] - [Date]
- [Deadline 4] - [Date]

### Next Quarter
- [Deadline 5] - [Date]

---

## Alerts & Risks

### Revenue Alerts
- [Any revenue below target or declining trend]

### Project Risks
- [Projects at risk or delayed]

### System Alerts
- [Any AI Employee system issues]

---

## Next Actions

1. [Immediate action for this week]
2. [Follow-up action for the week]
3. [Planning action for the month]

---

*Generated by AI Employee v0.1 - Monday Morning CEO Briefing*
```

### 7. Save the briefing
Save to `Briefings/YYYY-MM-DD_Monday_Briefing.md`

### 8. Update Dashboard
- Update `Dashboard.md` with key metrics from the briefing
- Update revenue tracking if available
- Note any action items from the briefing

### 9. Log the briefing
Append to `Logs/briefings.json`:
```json
{
  "YYYY-MM-DD_Monday_Briefing.md": {
    "timestamp": "<ISO-8601 timestamp>",
    "reporting_period_start": "<ISO-8601 start date>",
    "reporting_period_end": "<ISO-8601 end date>",
    "revenue_this_week": <amount>,
    "tasks_completed": N,
    "bottlenecks_identified": N,
    "projects_active": N,
    "optimization_suggestions": N
  }
}
```

### 10. Create actionable suggestions (for proactive behavior)
Look for patterns and create suggestions:

**Examples of proactive suggestions:**
- "I noticed we spent $200 on software we don't use; shall I cancel the subscription?"
- "Client response time averaged 48 hours this week (above 24h target) - consider implementing auto-responder?"
- "Project Beta is 2 days behind schedule - should I adjust priorities?"
- "No new LinkedIn posts this week - would you like me to draft some?"

Add these suggestions to the briefing and create corresponding tasks in `Needs_Action/` for review.

## Important rules

**DO:**
- Read Business_Goals.md for targets and metrics
- Review the full week's activity (Done/, Needs_Action/, Plans/)
- Identify bottlenecks with root causes
- Generate proactive, actionable suggestions
- Use the standard CEO Briefing format
- Highlight revenue trends vs. targets
- Flag subscriptions/tools that need review
- Note upcoming deadlines
- Save to `Briefings/` folder with clear filename
- Update Dashboard.md with briefing summary
- Log all briefings for tracking

**DO NOT:**
- Guess revenue if no data exists (note limitation instead)
- Include excessive detail (keep it executive-friendly)
- Make baseless suggestions (ground in actual data)
- Ignore Business_Goals.md metrics and thresholds
- Skip the bottleneck analysis
- Forget the "proactive suggestions" - this is the standout feature

## CEO Briefing sections explained

### Executive Summary
- Quick overview: How was the week? What's the main takeaway?

### Revenue
- Money coming in, comparison to targets, MTD progress
- This is the "business health" indicator

### Completed Tasks
- What got done, by category
- Key wins to celebrate

### Bottlenecks
- What went wrong or took too long
- Root cause analysis

### Proactive Suggestions
- **This is the standout feature** - the AI becomes a partner, not just a tool
- Suggestions for optimization, cost savings, process improvements

### Upcoming Deadlines
- What needs attention soon

### Next Actions
- Clear action items for the week ahead

## Example invocation

```
User: Generate the weekly CEO briefing

Claude: [Reads Business_Goals.md - $10,000 monthly target]
       [Reviews Done/ - 15 tasks completed this week]
       [Calculates revenue - $2,450 earned, 45% of monthly target]
       [Identifies bottleneck - Client B proposal took 5 days vs expected 2]
       [Analyzes subscriptions - Notion unused for 45 days]
       [Generates comprehensive CEO Briefing]
       [Saves to Briefings/2026-03-30_Monday_Briefing.md]
       [Creates suggestion: Cancel Notion subscription?]
       [Updates Dashboard.md]
       → Monday Morning CEO Briefing generated
```

## Notes

- This skill implements the "Standout Feature" from the hackathon document
- CEO Briefings transform AI from reactive to proactive
- Focus on business insights, not just task summaries
- Proactive suggestions are key - find patterns and recommend improvements
- Weekly audits typically run on Sunday night for Monday morning delivery
- All briefings are saved for historical analysis
- This is what makes the AI a "business partner" not just automation
