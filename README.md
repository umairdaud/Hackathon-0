AI Employee — Silver Tier
Personal AI Employee Hackathon 0: Building Autonomous FTEs in 2026

1. Overview
AI Employee is a local-first autonomous agent system that manages tasks through a file-based state machine. It uses Claude Code as the reasoning engine, Python watchers as the sensory layer, and Playwright-based MCP handlers as the execution layer.
The system processes tasks by moving files through folders:
Watchers → Needs_Action/ → Claude Code (with Skills) → Plans/ or Pending_Approval/ or Done/
                                                        ↓
                                           Human moves to Approved/
                                                        ↓
                                           Executor (Python) → Done/

Architecture Principle:

Python Watchers = Eyes (perception only — never decide)
Claude Code + CLAUDE.md + Skills = Brain (all reasoning and routing)
Executor + MCP Handlers = Hands (action execution after approval)


2. Architecture & Components

Core Components

┌─────────────────────┬─────────────────────────────────────────────────────┬─────────────────────────────┐
│ Component           │ File(s)                                            │ Role                        │
├─────────────────────┼─────────────────────────────────────────────────────┼─────────────────────────────┤
│ Filesystem Watcher  │ watchers/filesystem_watcher.py                     │ Monitors Inbox/, creates    │
│                     │                                                     │ FILE_* tasks                │
├─────────────────────┼─────────────────────────────────────────────────────┼─────────────────────────────┤
│ Gmail Watcher       │ watchers/gmail_watcher.py                          │ Monitors Gmail, creates     │
│                     │                                                     │ FILE_email_* tasks          │
├─────────────────────┼─────────────────────────────────────────────────────┼─────────────────────────────┤
│ LinkedIn Generator  │ watchers/linkedin_generator.py                     │ Generates LinkedIn post     │
│                     │                                                     │ tasks daily                 │
├─────────────────────┼─────────────────────────────────────────────────────┼─────────────────────────────┤
│ Claude Code         │ Triggered via trigger.py or manual                 │ Classifies tasks, routes    │
│                     │ `claude --print` command                           │ outputs, writes plans and   │
│                     │                                                     │ approvals                   │
├─────────────────────┼─────────────────────────────────────────────────────┼─────────────────────────────┤
│ Executor            │ executor.py                                        │ Watches Approved/, calls    │
│                     │                                                     │ MCP handlers                │
├─────────────────────┼─────────────────────────────────────────────────────┼─────────────────────────────┤
│ Gmail MCP           │ mcp/gmail.py                                       │ Sends emails via Playwright │
├─────────────────────┼─────────────────────────────────────────────────────┼─────────────────────────────┤
│ LinkedIn MCP        │ mcp/linkedin.py                                    │ Posts to LinkedIn via       │
│                     │                                                     │ Playwright                  │
├─────────────────────┼─────────────────────────────────────────────────────┼─────────────────────────────┤
│ Scheduler           │ scheduled_tasks.py                                 │ Creates daily/weekly task   │
│                     │                                                     │ files via cron              │
├─────────────────────┼─────────────────────────────────────────────────────┼─────────────────────────────┤
│ Trigger             │ trigger.py                                         │ Calls Claude Code when      │
│                     │                                                     │ tasks exist in Needs_Action/│
└─────────────────────┴─────────────────────────────────────────────────────┴─────────────────────────────┘

Vault Folder Structure

┌─────────────────┬──────────────────────────────────────────────────────────────┐
│ Folder          │ Purpose                                                       │
├─────────────────┼──────────────────────────────────────────────────────────────┤
│ Inbox/          │ User drops files here (watchers move from here)              │
├─────────────────┼──────────────────────────────────────────────────────────────┤
│ Needs_Action/   │ FILE_*.md tasks waiting for Claude                            │
├─────────────────┼──────────────────────────────────────────────────────────────┤
│ Plans/          │ PLAN_*.md files for COMPLEX tasks                             │
├─────────────────┼──────────────────────────────────────────────────────────────┤
│ Pending_Approval│ APPROVAL_*.md files awaiting human decision                  │
├─────────────────┼──────────────────────────────────────────────────────────────┤
│ Approved/       │ Human-approved files ready for execution                      │
├─────────────────┼──────────────────────────────────────────────────────────────┤
│ Rejected/       │ Human-rejected files (audit record)                            │
├─────────────────┼──────────────────────────────────────────────────────────────┤
│ Done/           │ RESULT_*.md completed tasks                                    │
├─────────────────┼──────────────────────────────────────────────────────────────┤
│ Logs/           │ System logs and audit trail (activity.md, JSON logs)         │
├─────────────────┼──────────────────────────────────────────────────────────────┤
│ Briefings/      │ CEO briefings and weekly reports                              │
├─────────────────┼──────────────────────────────────────────────────────────────┤
│ Templates/      │ Reusable templates                                             │
└─────────────────┴──────────────────────────────────────────────────────────────┘

Agent Skills (.claude/skills/)

All AI logic is implemented as Agent Skills — Claude Code reads these natively from the ROOT `.claude/skills/` directory (NOT from the vault).

Available Skills (23 total):

┌─────────────────────────────┬──────────────────────────────────────────────────────────────┐
│ Skill Name                  │ Purpose                                                      │
├─────────────────────────────┼──────────────────────────────────────────────────────────────┤
│ classifier                  │ Classify every task as SIMPLE/COMPLEX/SENSITIVE/             │
│                             │ APPROVAL_EXECUTION/PLAN_EXECUTION/SCHEDULED_TASK             │
├─────────────────────────────┼──────────────────────────────────────────────────────────────┤
│ planner                     │ Write PLAN_ files for COMPLEX tasks                          │
├─────────────────────────────┼──────────────────────────────────────────────────────────────┤
│ approval-writer             │ Write APPROVAL_ files for SENSITIVE tasks                   │
├─────────────────────────────┼──────────────────────────────────────────────────────────────┤
│ process-vault               │ Process vault tasks (Bronze Tier - basic workflow)          │
├─────────────────────────────┼──────────────────────────────────────────────────────────────┤
│ silver-vault-processor      │ Process vault tasks (Silver Tier - full integration)        │
├─────────────────────────────┼──────────────────────────────────────────────────────────────┤
│ executor                    │ Execute approved actions or simple tasks                    │
├─────────────────────────────┼──────────────────────────────────────────────────────────────┤
│ check-system-health         │ Verify system components are running                        │
├─────────────────────────────┼──────────────────────────────────────────────────────────────┤
│ generate-daily-briefing    │ Create daily summaries                                      │
├─────────────────────────────┼──────────────────────────────────────────────────────────────┤
│ generate-weekly-audit      │ Create weekly CEO audit reports                             │
├─────────────────────────────┼──────────────────────────────────────────────────────────────┤
│ create-linkedin-post       │ Draft LinkedIn posts                                       │
├─────────────────────────────┼──────────────────────────────────────────────────────────────┤
│ post-linkedin              │ Execute LinkedIn posting via MCP (alternative handler)    │
├─────────────────────────────┼──────────────────────────────────────────────────────────────┤
│ linkedin-post              │ Draft and manage LinkedIn posts (alternative handler)     │
├─────────────────────────────┼──────────────────────────────────────────────────────────────┤
│ send-email                 │ Execute email sending via MCP                              │
├─────────────────────────────┼──────────────────────────────────────────────────────────────┤
│ execute-plan               │ Execute multi-step plans                                   │
├─────────────────────────────┼──────────────────────────────────────────────────────────────┤
│ explainer                  │ Explain concepts (SIMPLE tasks)                            │
├─────────────────────────────┼──────────────────────────────────────────────────────────────┤
│ summarizer                 │ Summarize content (SIMPLE tasks)                           │
├─────────────────────────────┼──────────────────────────────────────────────────────────────┤
│ formatter                  │ Format and convert content (SIMPLE tasks)                  │
├─────────────────────────────┼──────────────────────────────────────────────────────────────┤
│ email-reader               │ [DEPRECATED] Process Gmail task files                      │
├─────────────────────────────┼──────────────────────────────────────────────────────────────┤
│ email-drafter              │ [DEPRECATED] Draft email replies for approval              │
├─────────────────────────────┼──────────────────────────────────────────────────────────────┤
│ linkedin-post-drafter      │ [DEPRECATED] Draft LinkedIn posts                          │
├─────────────────────────────┼──────────────────────────────────────────────────────────────┤
│ dashboard-updater          │ Update Dashboard.md after each session                     │
├─────────────────────────────┼──────────────────────────────────────────────────────────────┤
│ logger                     │ Append entries to Logs/activity.md or JSON logs            │
├─────────────────────────────┼──────────────────────────────────────────────────────────────┤
│ skill-creator              │ Create, evaluate, and improve skills                       │
└─────────────────────────────┴──────────────────────────────────────────────────────────────┘

**Note:** Deprecated skills (email-reader, email-drafter, linkedin-post-drafter) are kept for backward compatibility but `silver-vault-processor` should be used instead. Alternate handlers (post-linkedin, create-linkedin-post, send-email) provide additional flexibility.

3. Tier Compliance

Bronze Tier ✅

- Obsidian vault with Dashboard.md and Company_Handbook.md
- Filesystem watcher (filesystem_watcher.py) creating FILE_* tasks
- Claude Code reading from and writing to vault
- Folder structure: Inbox/, Needs_Action/, Plans/, Pending_Approval/, Approved/, Done/, Logs/
- Basic task classification: SIMPLE → Done, COMPLEX → Plans, SENSITIVE → Pending_Approval
- Agent Skills: classifier, planner, approval-writer, explainer, summarizer, formatter, logger
- Process vault using process-vault skill

Silver Tier ✅

- All Bronze Tier features PLUS:
- Gmail watcher (gmail_watcher.py) creating FILE_email_* tasks
- LinkedIn generator (linkedin_generator.py) creating FILE_linkedin_* tasks
- Full Silver pipeline: Gmail → Claude → Approval → Executor → Done
- LinkedIn auto-posting pipeline: Generator → Claude drafts → Approval → Executor posts
- Executor (executor.py) monitoring Approved/ and calling MCP handlers
- MCP handlers using Playwright for Gmail and LinkedIn automation
- Human-in-the-loop approval workflow (Pending_Approval → Approved → Executor)
- Scheduling via cron (scheduled_tasks.py + crontab.txt):
  - Daily briefing at 8:00 AM
  - Weekly audit on Sunday 9:00 PM
  - Health check every 2 hours
  - Trigger Claude every 5 minutes during work hours
- Enhanced skills: executor, dashboard-updater, check-system-health, generate-daily-briefing, generate-weekly-audit
- Vault processing using silver-vault-processor skill (replaces deprecated email-reader/email-drafter/linkedin-post-drafter)
- Business metrics tracking in Dashboard.md with CEO Briefing


4. Prerequisites

Required Software

┌─────────────────┬──────────────┬──────────────────────────────────────────────┐
│ Component       │ Version      │ Purpose                                     │
├─────────────────┼──────────────┼──────────────────────────────────────────────┤
│ Claude Code     │ Active       │ Primary reasoning engine (CLI tool)         │
│                 │ subscription │                                              │
├─────────────────┼──────────────┼──────────────────────────────────────────────┤
│ Python          │ 3.12+        │ Watchers, executor, scheduler               │
├─────────────────┼──────────────┼──────────────────────────────────────────────┤
│ uv              │ Latest       │ Python project management                  │
├─────────────────┼──────────────┼──────────────────────────────────────────────┤
│ Playwright      │ Latest       │ MCP browser automation for Gmail/LinkedIn  │
├─────────────────┼──────────────┼──────────────────────────────────────────────┤
│ Google API      │ 2.0.0+       │ Gmail integration                           │
│ Client          │              │                                              │
└─────────────────┴──────────────┴──────────────────────────────────────────────┘

Install Dependencies

```bash
cd ai_employee_project
uv sync
uv add playwright
uv run playwright install chromium
```

The `pyproject.toml` includes:
- watchdog (filesystem monitoring)
- python-dotenv (configuration)
- google-auth, google-auth-oauthlib, google-auth-httplib2, google-api-python-client (Gmail)
- pypdf2 (PDF processing)

5. Environment Setup

.env File (create in ai_employee_project/):

```bash
# REQUIRED: Path to AI_Employee_Vault
VAULT_PATH=/mnt/d/Q4 - Updated/Hackathons/Hackathon 0/Hackathon 0/AI_Employee_Vault

# DROP_FOLDER: Optional - where filesystem watcher looks for dropped files
DROP_FOLDER=/mnt/d/Q4 - Updated/Hackathons/Hackathon 0/Hackathon 0/AI_Drop

# Gmail Configuration
CREDENTIALS_PATH=/mnt/d/Q4 - Updated/Hackathons/Hackathon 0/Hackathon 0/ai_employee_project/credentials.json
TOKEN_PATH=/mnt/d/Q4 - Updated/Hackathons/Hackathon 0/Hackathon 0/ai_employee_project/token.json
CHECK_INTERVAL=120
MARK_READ=false
GMAIL_QUERY=is:unread is:important

# LinkedIn Configuration
LINKEDIN_CHECK_INTERVAL=300
LINKEDIN_URL=https://www.linkedin.com

# Executor Configuration
EXECUTOR_CHECK_INTERVAL=60

# TESTING: Set to true during testing to log actions without executing
DRY_RUN=false
```

⚠️ **Important**: Set `DRY_RUN=true` while testing. Change to `false` only after confirming the full pipeline works.

Gmail API Setup

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create project → Enable Gmail API
3. Create OAuth credentials (Desktop app type)
4. Download `credentials.json` → place in `ai_employee_project/`
5. Run: `uv run python gmail_auth_test.py` → follow browser prompts → generates `token.json`

Note: The Gmail watcher requires OAuth 2.0 credentials. The first run will open a browser for authorization.

Skills Location

Skills are located in the ROOT `.claude/skills/` directory (project root, not inside the vault). Claude Code automatically reads skills from this location.


6. How to Start the System

Option A: Manual Terminal Startup (Recommended for testing)

**Terminal 1 — Filesystem Watcher**
```bash
cd ai_employee_project
uv run python watchers/filesystem_watcher.py
```

**Terminal 2 — Gmail Watcher** (requires token.json from Gmail API setup)
```bash
cd ai_employee_project
uv run python watchers/gmail_watcher.py
```

**Terminal 3 — LinkedIn Generator**
```bash
cd ai_employee_project
uv run python watchers/linkedin_generator.py
```

**Terminal 4 — Executor**
```bash
cd ai_employee_project
uv run python executor.py
```

Option B: Trigger Claude Code

**Manually** (from vault directory):
```bash
cd AI_Employee_vault
claude --print "Process all FILE_* tasks in Needs_Action/"
```

**Automatically via trigger.py**:
```bash
cd ai_employee_project
uv run python trigger.py
```

The trigger script checks if Needs_Action/ has FILE_*.md files and calls Claude Code if found.

Option C: PM2 Production Startup

Keep everything running 24/7:
```bash
pm2 start ecosystem.config.js
pm2 save
pm2 startup
```

Note: An `ecosystem.config.js` file is not included by default. Create one based on the processes above if using PM2.

System Startup Order

1. Start Executor first (monitors Approved/ folder)
2. Start all watchers (Filesystem, Gmail, LinkedIn)
3. Trigger Claude Code manually or wait for cron to trigger
4. Verify by dropping a test file into `Inbox/` or checking Dashboard.md

Verification

1. Drop a test file into `Inbox/` folder
2. Filesystem watcher should create `FILE_*.md` in `Needs_Action/`
3. Run trigger or wait for cron
4. Claude should process and create `RESULT_*.md` in `Done/`
5. Check `Dashboard.md` for updated status
6. Check `Logs/activity.md` for audit trail

7. How the System Works

The system operates on a file-based state machine. All task processing flows through Claude Code using skills.

**Master Flow:**

```
[Watchers] → Needs_Action/FILE_*.md → [Claude Code + Skills] → [Classification]
                                                              ↓
                                                              ├─ SIMPLE → executor → Done/RESULT_*.md
                                                              ├─ COMPLEX → planner → Plans/PLAN_*.md
                                                              └─ SENSITIVE → approval-writer → Pending_Approval/APPROVAL_*.md
                                                                                        ↓
                                                                                    [Human Review]
                                                                                        ↓
                                                                                    Approved/
                                                                                        ↓
                                                                                    executor → Done/RESULT_*.md
```

**Processing Trigger**

Claude Code must be explicitly triggered:

1. **Manual**: Run from vault directory:
   ```bash
   cd AI_Employee_Vault
   claude --print "Process all FILE_* tasks in Needs_Action/"
   ```

2. **Automatic**: Via `trigger.py` or cron job (every 5 min during work hours)

Claude reads `CLAUDE.md` instructions, processes all `FILE_*.md` in `Needs_Action/`, and executes the workflow.

**Skill Integration**

For Silver Tier, Claude should use `silver-vault-processor` skill which:

1. Calls `classifier` skill first on every task
2. Routes based on classification:
   - SIMPLE → calls `executor` skill
   - COMPLEX → calls `planner` skill
   - SENSITIVE → calls `approval-writer` skill
3. After all tasks, calls `dashboard-updater` skill
4. All actions logged via `logger` skill

**Filesystem Task Flow**

```
User drops file → Inbox/ → filesystem_watcher creates FILE_*.md in Needs_Action/
                                         ↓
                                  Claude processes (triggered)
                                         ↓
                              classifier determines task type
                                         ↓
                    ┌────────────────────┴────────────────────┐
                    ↓                    ↓                    ↓
            SIMPLE → executor     COMPLEX → planner    SENSITIVE → approval-writer
                    ↓                    ↓                    ↓
               Done/               Plans/            Pending_Approval/
                                                     (human reviews → Approved/)
                                                             ↓
                                                        executor → Done/
```

**Gmail Task Flow**

```
Important unread email in Gmail
         ↓
gmail_watcher polls Gmail API
         ↓
Creates FILE_email_*.md in Needs_Action/ with metadata:
  - from, subject, email_id, priority, body
         ↓
Claude processes via silver-vault-processor
         ↓
Classifier determines task type based on content:
  - Info request / simple question → SIMPLE → executor → Done/
  - Multi-step response needed → COMPLEX → planner → Plans/
  - Reply needed → SENSITIVE → approval-writer → Pending_Approval/
         ↓
For SENSITIVE: approval-writer creates APPROVAL_*.md with draft reply
         ↓
Human reviews in Obsidian, moves to Approved/ or Rejected/
         ↓
Executor detects Approved/ → calls mcp/gmail.py (Playwright)
         ↓
MCP opens Gmail, finds thread, sends reply
         ↓
Result: RESULT_*.md in Done/
```

**LinkedIn Post Flow**

```
linkedin_generator runs daily (configurable interval)
         ↓
Creates FILE_linkedin_*.md in Needs_Action/ with post request
         ↓
Claude processes via silver-vault-processor
         ↓
Classifier: LinkedIn post request = SENSITIVE → approval-writer
         ↓
approval-writer creates APPROVAL_*.md with full post content drafted
         ↓
Human reviews in Obsidian, moves to Approved/ or Rejected/
         ↓
Executor detects Approved/ → calls mcp/linkedin.py (Playwright)
         ↓
MCP opens LinkedIn, clicks "Start a post", fills content, posts
         ↓
Result: RESULT_*.md in Done/
```

**Scheduled Task Flow**

```
cron triggers scheduled_tasks.py with task_type argument
         ↓
Creates FILE_*.md in Needs_Action/ with source: scheduler
  - daily_briefing: Generate summary of yesterday's activity
  - weekly_audit: Comprehensive CEO Briefing
  - health_check: Verify system components running
         ↓
Claude processes via silver-vault-processor
         ↓
Classifier identifies as SCHEDULED_TASK
         ↓
Routes to appropriate handling:
  - daily_briefing → generate-daily-briefing skill
  - weekly_audit → generate-weekly-audit skill
  - health_check → check-system-health skill
         ↓
Results written to Done/ or Briefings/
         ↓
Logger skill logs the task
         ↓
Dashboard-updater skill updates Dashboard.md
```

**Complex Task Flow**

```
Task arrives with multi-step requirements → classifier: COMPLEX
         ↓
planner skill creates PLAN_*.md in Plans/ with:
  - Objective
  - Steps with checkboxes
  - Skills required
  - Execution order
  - Risks and mitigation
  - Next action (what human should do)
         ↓
Human reviews plan in Obsidian, decides whether to:
  - Execute via manual step-by-step
  - Decompose further
  - Convert to SENSITIVE tasks for approval
         ↓
If human takes action on plan, may create additional FILE_* tasks
or move components to Approved/ for execution via executor skill
```

**Executor Action Flow**

```
executor.py (Python daemon) polls Approved/ every EXECUTOR_CHECK_INTERVAL seconds
         ↓
Finds APPROVAL_*.md file
         ↓
Parses action payload (action: type, to:, subject:, body:, content:, etc.)
         ↓
Calls appropriate MCP handler:
  - action: reply_email → mcp/gmail.py → reply_email()
  - action: post_linkedin → mcp/linkedin.py → post_linkedin()
  - action: send_email → mcp/gmail.py → send_email()
         ↓
MCP uses Playwright to open browser, perform action
         ↓
Executor creates RESULT_*.md in Done/ with success/failure status
         ↓
Moves APPROVAL_*.md to Done/
         ↓
Logger skill logs the execution
```

**Dashboard Updates**

After every Claude Code processing session:

```
silver-vault-processor calls dashboard-updater skill
         ↓
Counts files in all folders
         ↓
Reads Logs/activity.md
         ↓
Reads Company_Handbook.md for business goals
         ↓
Calculates metrics: tasks completed, approval rate, avg time, by source/by type
         ↓
Generates CEO Briefing section
         ↓
Updates Dashboard.md in place with:
  - System Status table
  - CEO Briefing with business metrics
  - Recent Activity
  - Alerts (pending approvals > 12 hours)
  - Weekly Stats comparison
```


8. Task Classification Rules

Silver Tier uses the **classifier** skill which supports 6 task types:

┌────────────────────┬─────────────────────────────────────────────────────────────┬──────────────────────────────────────┐
│ Task Type          │ When to Use                                                 │ Output                               │
├────────────────────┼─────────────────────────────────────────────────────────────┼──────────────────────────────────────┤
│ SIMPLE             │ Explanation, summary, format, conversion, analysis,         │ executor → Done/RESULT_*.md         │
│                    │ direct answers requiring no external actions               │                                      │
├────────────────────┼─────────────────────────────────────────────────────────────┼──────────────────────────────────────┤
│ COMPLEX            │ Multi-step tasks, research, planning, architecture,         │ planner → Plans/PLAN_*.md           │
│                    │ tasks with dependencies or external resources needed       │                                      │
├────────────────────┼─────────────────────────────────────────────────────────────┼──────────────────────────────────────┤
│ SENSITIVE          │ Any external action: send email, post LinkedIn, payments,  │ approval-writer → Pending_Approval/ │
│                    │ delete files, contact external parties                     │ APPROVAL_*.md                        │
├────────────────────┼─────────────────────────────────────────────────────────────┼──────────────────────────────────────┤
│ APPROVAL_EXECUTION │ Task is in Approved/ folder - human already approved       │ executor → Done/RESULT_*.md         │
├────────────────────┼─────────────────────────────────────────────────────────────┼──────────────────────────────────────┤
│ PLAN_EXECUTION     │ Plan execution requested - execute PLAN_*.md steps         │ executor → Done/RESULT_*.md         │
├────────────────────┼─────────────────────────────────────────────────────────────┼──────────────────────────────────────┤
│ SCHEDULED_TASK     │ Created by scheduler (daily_briefing, weekly_audit,        │ Special handling (see below)        │
│                    │ health_check)                                               │                                      │
└────────────────────┴─────────────────────────────────────────────────────────────┴──────────────────────────────────────┘

**Classification Guidelines:**

- **When in doubt between COMPLEX and SENSITIVE → choose SENSITIVE** (safest)
- **When in doubt between SIMPLE and COMPLEX → choose COMPLEX** (safest)
- **Any action that affects external systems → SENSITIVE**
- **Multi-step with dependencies → COMPLEX**
- **Single-step reasoning → SIMPLE**

**Source-Specific Classification:**

- **Gmail tasks** (source: gmail):
  - Info request → SIMPLE (answer directly)
  - Problem report needing research → COMPLEX
  - Reply/follow-up needed → SENSITIVE (requires approval)

- **LinkedIn tasks** (source: linkedin):
  - Draft a post (not publish) → COMPLEX
  - Post/publish/reply → SENSITIVE

- **Filesystem tasks** (source: filesystem):
  - Standard classification rules apply

- **Scheduler tasks** (source: scheduler):
  - Classified as SCHEDULED_TASK by classifier
  - Handled by scheduled task handlers

**Safety Boundaries:**

```
Action                    Auto?   Always Requires Approval?
────────────────────────────────────────────────────────────
Email replies             No      Yes (except to known contacts MAYBE)
Email send (new)          No      Yes (always)
LinkedIn posts            No      Yes (always)
File deletion             No      Yes (always)
File creation             Yes     No
Payments                  No      Yes (always)
External API calls        No      Yes (always)
Contact external people   No      Yes (always)
```

9. Human-in-the-Loop Workflow

All SENSITIVE tasks require human approval before execution:

```
Claude → approval-writer → Pending_Approval/APPROVAL_*.md
                          ↓
                   [Human Review in Obsidian]
                          ↓
        ┌─────────────────┴─────────────────┐
        ↓                                   ↓
   Move to                               Move to
   Approved/                             Rejected/
        ↓                                   ↓
   executor.py executes                No action taken
        ↓
   Done/RESULT_*.md
```

**Approval Files** (`APPROVAL_*.md`) contain:

```markdown
---
type: approval_request
action: linkedin_post | email_reply | email_send | other
source: FILE_linkedin_20250330_123456.md
created: 2025-03-30T12:34:56Z
risk_level: high
status: pending
---

# Approval Required

## Task Summary
<Summary of what the task is asking>

## Risk Assessment
<Why this requires human approval>

## Proposed Action
<Exactly what will happen if approved>

## Draft Content
<Exact text that will be sent or posted — nothing paraphrased>

## Expected Outcome
<What the result looks like if executed>

## To Approve
Move this file to: Approved/

## To Reject
Move this file to: Rejected/
```

**Your Role:**

1. Open `Pending_Approval/` folder in Obsidian
2. Read each `APPROVAL_*.md` file
3. Review the proposed action and draft content
4. If acceptable → drag file to `Approved/`
5. If not acceptable → drag file to `Rejected/`
6. Executor will automatically pick up files in `Approved/` and execute them

**Timing:**

- Executor polls `Approved/` every `EXECUTOR_CHECK_INTERVAL` seconds (default: 60)
- Once file is moved to `Approved/`, execution begins within ~1 minute
- After execution, file is moved to `Done/` with `RESULT_*.md`

**Notification:**

The system does not proactively notify when approvals are needed or completed. Check:
- `Pending_Approval/` folder for pending items
- `Done/` folder for completed actions
- `Dashboard.md` for status summary

**Escalation Alerts:**

Dashboard will flag approvals pending > 12 hours in the "Alerts" section.

10. Scheduling

Install Cron Jobs

1. Edit `ai_employee_project/crontab.txt` to replace `/path/to/project` and `/path/to/vault` with your actual paths:

```bash
# Example crontab.txt (replace paths):
*/5 9-18 * * 1-5 cd /path/to/vault && /usr/local/bin/claude --print "Process all FILE_* tasks in Needs_Action/" >> /path/to/vault/Logs/cron.log 2>&1
0 8 * * * cd /path/to/project && uv run python scheduled_tasks.py daily_briefing >> /path/to/vault/Logs/cron.log 2>&1
0 21 * * 0 cd /path/to/project && uv run python scheduled_tasks.py weekly_audit >> /path/to/vault/Logs/cron.log 2>&1
0 */2 * * * cd /path/to/project && uv run python scheduled_tasks.py health_check >> /path/to/vault/Logs/cron.log 2>&1
```

2. Install the cron jobs:
```bash
crontab ai_employee_project/crontab.txt
crontab -l  # verify
```

Scheduled Tasks

┌─────────────────────────┬─────────────────────┬────────────────────────────────────────┐
│ Schedule                │ Task                │ Command                                │
├─────────────────────────┼─────────────────────┼────────────────────────────────────────┤
│ Every 5 min (Mon-Fri    │ Trigger Claude      │ trigger.py (via cron)                  │
│ 9:00 AM - 6:00 PM)      │ Code processing     │                                        │
├─────────────────────────┼─────────────────────┼────────────────────────────────────────┤
│ Daily at 8:00 AM        │ Daily briefing     │ scheduled_tasks.py daily_briefing      │
├─────────────────────────┼─────────────────────┼────────────────────────────────────────┤
│ Weekly (Sun) 9:00 PM    │ Weekly audit       │ scheduled_tasks.py weekly_audit        │
├─────────────────────────┼─────────────────────┼────────────────────────────────────────┤
│ Every 2 hours           │ Health check       │ scheduled_tasks.py health_check        │
└─────────────────────────┴─────────────────────┴────────────────────────────────────────┘

**Task Types:**

- **daily_briefing**: Summarizes yesterday's completed tasks, current pending items, and system status
- **weekly_audit**: Comprehensive CEO Briefing with metrics, bottlenecks, and strategic suggestions
- **health_check**: Verifies all watchers are running, check log timestamps, disk space

**Custom Scheduling:**

Modify `scheduled_tasks.py` to add additional task types, or adjust intervals in crontab.txt.

**Manual Trigger:**

```bash
cd ai_employee_project
uv run python scheduled_tasks.py daily_briefing
uv run python scheduled_tasks.py weekly_audit
uv run python scheduled_tasks.py health_check
```

11. MCP Handlers

Both MCP handlers use Playwright browser automation to interact with web interfaces. They are **not** separate servers - they are Python functions called directly by the executor.

**Gmail MCP** (`mcp/gmail.py`)

Functions:
- `reply_email(to, subject, body, original_subject)` - Reply to an existing email thread
- `send_email(to, subject, body)` - Send a new email

Behavior:
1. Opens Gmail (https://mail.google.com) in Chromium browser
2. Waits for Gmail to load (uses existing logged-in session)
3. For replies: searches for thread by subject/from, opens it, clicks Reply
4. For new emails: clicks Compose
5. Fills recipient, subject, body fields
6. Clicks Send
7. Waits for confirmation toast
8. Closes browser

**LinkedIn MCP** (`mcp/linkedin.py`)

Function:
- `post_linkedin(content)` - Create and publish a LinkedIn post

Behavior:
1. Opens LinkedIn (https://www.linkedin.com) in Chromium browser
2. Waits for page to load (uses existing logged-in session)
3. Clicks "Start a post" button
4. Waits for post editor/modal
5. Fills content into rich text editor
6. Clicks "Post" button
7. Waits for confirmation
8. Closes browser

**Important Requirements:**

⚠️ Both handlers require an **active browser session** - you must be logged in to Gmail/LinkedIn in the Chromium browser that Playwright opens.

Because `headless=False` is used (for reliability), you'll see browser windows open during execution. Keep your browser session persistent by not clearing cookies.

**Troubleshooting:**

- First time: Open Gmail/LinkedIn manually in Chromium and log in before starting the system
- If login expires: browser will show login page → MCP will fail → check logs and manually log in again
- Use `DRY_RUN=true` to test without actually executing actions

12. Security

Credential Management

✅ **Never commit secrets to Git**

Files to keep out of version control (`.gitignore` must include):

- `.env` - Environment configuration (contains paths, DRY_RUN flag)
- `token.json` - Gmail OAuth user access token (sensitive!)
- `credentials.json` - Gmail OAuth app credentials (medium sensitivity)

Actual file locations:

- `ai_employee_project/credentials.json` - Google OAuth client ID/secret
- `ai_employee_project/token.json` - User access token (generated)
- `ai_employee_project/.env` - Configuration (safe to share example with placeholders)

What is Never Automated Without Approval (Hard Enforced)

- **Sending any email** - All emails require human approval via Pending_Approval/
- **Posting to LinkedIn** - All posts require human approval via Pending_Approval/
- **Any financial transaction** - Not implemented, but would require approval
- **Deleting files outside vault** - Executor only operates within vault folders
- **Bulk operations** - Each individual action requires separate approval

Human-in-the-Loop (HITL) Enforcement:

1. SENSITIVE tasks go to `Pending_Approval/` automatically by Claude
2. Executor only processes files in `Approved/` folder
3. No bypass mechanism exists - approval is a hard requirement
4. Approved actions are logged to `Logs/activity.md` and `Logs/YYYY-MM-DD.json`

DRY_RUN Mode

Set `DRY_RUN=true` in `.env` to **log all intended actions without executing them**. This is critical for testing.

What DRY_RUN affects:
- Filesystem watcher: still creates FILE_*.md files
- Gmail watcher: logs email detection but doesn't create task files
- Executor: logs action that would be taken but doesn't call MCP
- MCP handlers: log intent but don't actually interact with browser

How to test the full pipeline:
1. Set `DRY_RUN=true` initially
2. Drop file, verify FILE_*.md created in Needs_Action/
3. Trigger Claude, verify output file created in Done/
4. For email/LinkedIn: verify APPROVAL_*.md created in Pending_Approval/
5. Once confident all steps work, set `DRY_RUN=false`
6. Do a single real approval to verify MCP execution
7. Monitor logs closely

Logging & Auditing

All actions are logged:
- `Logs/activity.md` - Human-readable activity log (append-only)
- `Logs/YYYY-MM-DD.json` - Structured JSON logs per day (90-day retention per spec)
- `Logs/gmail.log` - Gmail watcher specific log
- `Logs/linkedin.log` - LinkedIn generator log
- `Logs/trigger.log` - Trigger script log
- `Logs/cron.log` - Cron job output (if configured)

Permissions Model

```
Tier        Automation Level      Approval Required
────────────────────────────────────────────────────────────
Bronze       None (all via Claude) N/A (no external actions)
Silver      Partial (SIMPLE tasks) All external actions (email/LinkedIn)
```

13. Troubleshooting

**Files not processed**

- Check: `Needs_Action/` folder contains `FILE_*.md` files
- Run trigger manually: `uv run python trigger.py`
- Or run Claude directly from vault: `claude --print "Process all FILE_* tasks in Needs_Action/"`
- Check `Logs/trigger.log` for errors

**Gmail watcher fails to start**

- Verify `token.json` exists at path specified in `.env`
- Run `uv run python gmail_auth_test.py` to regenerate token
- Check `CREDENTIALS_PATH` and `TOKEN_PATH` in `.env` are correct
- Token may be expired - delete `token.json` and re-run `gmail_auth_test.py`
- Check `Logs/` for Gmail API errors

**Gmail watcher running but no emails detected**

- Verify `GMAIL_QUERY` in `.env` matches your Gmail search
- Check that emails are unread and marked important (if using default query)
- Test the query directly in Gmail to verify it returns results
- Check `MARK_READ=false` if you want to keep emails unread

**Executor not executing approved tasks**

- Confirm file is in `Approved/` folder (not `Pending_Approval/`)
- Check file name starts with `APPROVAL_` and has `.md` extension
- Verify `executor.py` is running (check process or `Logs/`)
- Check `EXECUTOR_CHECK_INTERVAL` in `.env` (default 60 seconds)
- Look in `Logs/linkedin.log` and `Logs/gmail.log` for MCP errors
- Check `activity.md` for executor entries
- Verify action: field in approval file is valid (reply_email, post_linkedin, send_email)

**LinkedIn post fails**

- Open LinkedIn manually in Chromium browser first and log in
- Keep that browser session open (Playwright reuses existing cookies)
- LinkedIn UI changes frequently - selectors in `mcp/linkedin.py` may need updates
- Check `Logs/linkedin.log` for specific error
- Try `DRY_RUN=true` first to test without posting
- Verify `LINKEDIN_URL` in `.env` is correct (default: https://www.linkedin.com)

**Claude not reading vault**

⚠️ **CRITICAL**: Claude Code must be run from **inside the vault directory**:

✅ Correct:
```bash
cd AI_Employee_Vault
claude --print "Process all FILE_* tasks in Needs_Action/"
```

❌ Wrong:
```bash
cd ai_employee_project
claude --print "..."  # Won't find vault properly
```

Claude uses current working directory as vault path. `trigger.py` handles this automatically.

**Skills not found / Claude says "I don't have access to that skill"**

- Skills must be in the **ROOT `.claude/skills/`** directory (project root)
- NOT in the vault's `.claude/skills/` (that directory doesn't exist)
- Each skill needs a `SKILL.md` file in its directory
- Check permissions: Claude must be able to read `.claude/skills/<skill>/SKILL.md`
- Verify skill name matches folder name exactly

**No FILE_* files appearing in Needs_Action/**

- Check watchers are running (separate terminals or PM2)
- Verify `VAULT_PATH` in `.env` points to correct vault
- For filesystem: drop files into `Inbox/` folder (not directly into Needs_Action/)
- For Gmail: check Gmail API credentials, ensure unread important emails exist
- Check watcher logs for errors
- Verify folders exist: `Inbox/`, `Needs_Action/`

**Approval files not moving to Done/ after execution**

- Executor moves approval files to `Done/` after execution
- If executor crashes during execution, file may stay in `Approved/`
- Check executor logs for errors
- Manually move file if executor failed but action succeeded
- Verify file permissions on `Approved/` and `Done/` folders

**Dashboard.md not updating**

- Dashboard is updated by `dashboard-updater` skill after Claude processing
- Ensure Claude completes successfully (check its output)
- Manual trigger: after Claude runs, it should call dashboard-updater automatically
- Check for errors in Claude's output about dashboard update
- Verify `Dashboard.md` is writable (not opened in another program)

**Cron jobs not running**

- Verify crontab installed: `crontab -l` should list your jobs
- Check cron syntax: use `crontab.guru` to validate times
- Cron logs: check system cron logs (`/var/log/syslog` or `/var/log/cron`)
- Output redirected to `Logs/cron.log` - check that file
- Paths in `crontab.txt` must be absolute paths
- Cron uses different environment - ensure `VAULT_PATH` etc are set correctly (either in crontab or .env referenced with absolute paths)

**Playwright browser issues**

- First run may need `playwright install chromium` (already done with `uv add playwright`)
- If browser fails to launch: check DISPLAY if on Linux (should work headless=False shows window)
- On WSL2: ensure X server running or use `headless=true` (not recommended)
- Chrome/Chromium not found: reinstall playwright dependencies
- Check logs for "Executable doesn't exist" errors

**High memory usage**

- Watchers are lightweight Python processes
- Executor is lightweight (polls every 60s by default)
- Main memory user is Chromium browser when MCP runs (Playwright)
- Consider closing unused browser tabs
- LinkedIn/Gmail sessions should stay logged in to avoid repeated auth

**Permission denied errors**

- Check folder permissions: vault and all subfolders must be writable
- Ensure no other program (Obsidian) has files locked
- On Linux/WSL: check file ownership with `ls -la`

**Cannot import module errors**

- Ensure virtual environment activated or using `uv run`
- Dependencies installed: `uv sync`
- If using system Python: `pip install -r requirements.txt` (not recommended)

**Log files growing too large**

- Logs are rotated manually: delete old logs from `Logs/` folder
- JSON logs: `activity.md` is append-only, consider archiving monthly
- Set up logrotate if on Linux

14. Project Status & Next Steps

Current Implementation: Silver Tier ✅

**Completed Features:**

- ✅ Filesystem watcher (Bronze)
- ✅ Gmail watcher with OAuth 2.0
- ✅ LinkedIn generator (content creation)
- ✅ Claude Code integration with CLAUDE.md orchestration
- ✅ Task classification (SIMPLE/COMPLEX/SENSITIVE)
- ✅ Human-in-the-loop approval workflow
- ✅ Executor with Playwright MCP handlers (Gmail & LinkedIn)
- ✅ Dashboard with business metrics & CEO Briefing
- ✅ Scheduled tasks (daily briefing, weekly audit, health check)
- ✅ Comprehensive logging (activity.md + JSON per day)
- ✅ Skills-based architecture (24 skills)
- ✅ Silver vault processor for unified workflow
- ✅ Process vault skill for Bronze tier

**Demo / Testing:**

1. Drop a text file into `Inbox/` → FILE_* created → RESULT_* in Done/
2. Send yourself an important Gmail → FILE_email_* created → APPROVAL_* for replies → executor sends
3. Wait for LinkedIn task → APPROVAL_* created → move to Approved/ → RESULT_* posted
4. Check `Dashboard.md` - should show updated metrics

**Security Model:**

- HITL (Human-in-the-Loop) enforced for all external actions
- .env, token.json, credentials.json in .gitignore
- DRY_RUN mode for safe testing
- Audit trail in Logs/ (append-only)
- No auto-approval mechanisms

**Known Limitations:**

- LinkedIn MCP depends on LinkedIn UI - may break if LinkedIn changes selectors
- Gmail MCP relies on Gmail web interface stability
- No retry logic for failed MCP actions (manual intervention required)
- Executive only supports email reply and LinkedIn post currently
- No Gold tier features yet (accounting integration, multi-platform social)

15. Project Structure

**Root Directory** (`/Hackathon 0/`)

```
.
├── ai_employee_project/           # Python codebase
│   ├── watchers/                  # Sensory layer ( perceiving external world)
│   │   ├── base_watcher.py       # Abstract base class for all watchers
│   │   ├── filesystem_watcher.py # Monitors Inbox/ → Needs_Action/
│   │   ├── gmail_watcher.py      # Monitors Gmail API → Needs_Action/
│   │   └── linkedin_generator.py # Generates LinkedIn tasks → Needs_Action/
│   ├── mcp/                       # MCP handlers (execution layer)
│   │   ├── __init__.py
│   │   ├── gmail.py              # Gmail automation via Playwright
│   │   └── linkedin.py           # LinkedIn automation via Playwright
│   ├── executor.py               # Daemon that executes Approved/ tasks
│   ├── trigger.py                # Script to trigger Claude Code
│   ├── scheduled_tasks.py        # Creates scheduled task files
│   ├── gmail_auth_test.py        # Test/initialize Gmail OAuth
│   ├── crontab.txt               # Cron job definitions
│   ├── pyproject.toml            # Python dependencies (uv)
│   ├── uv.lock                   # Locked dependencies
│   └── .env                      # Configuration (NEVER commit)
│
├── .claude/                       # CLAUDE.md skills repository (ROOT LOCATION!)
│   └── skills/                   # Claude Code reads skills from here
│       ├── SKILLS_EVALUATION_REPORT.md
│       ├── PHASE_1_SUMMARY.md
│       ├── SKILL_FIX_PLAN.md
│       ├── planner.md
│       ├── approval-writer/
│       ├── check-system-health/
│       ├── classifier/
│       ├── create-linkedin-post/
│       ├── dashboard-updater/
│       ├── email-drafter/         # [DEPRECATED - use silver-vault-processor]
│       ├── email-reader/          # [DEPRECATED - use silver-vault-processor]
│       ├── execute-plan/
│       ├── executor/
│       ├── explainer/
│       ├── formatter/
│       ├── generate-daily-briefing/
│       ├── generate-weekly-audit/
│       ├── linkedin-post/
│       ├── linkedin-post-drafter/ # [DEPRECATED - use linkedin-post]
│       ├── logger/
│       ├── planner/
│       ├── post-linkedin/
│       ├── process-vault/         # Bronze tier processor
│       ├── send-email/
│       ├── silver-vault-processor/ # Silver tier processor (main)
│       ├── skill-creator/         # Skill creation/evaluation tool
│       └── summarizer/
│
├── AI_Employee_Vault/            # The vault (Obsidian)
│   ├── Inbox/                    # Drop files here (watcher moves them)
│   ├── Needs_Action/             # FILE_*.md tasks wait for Claude
│   ├── Plans/                    # PLAN_*.md for COMPLEX tasks
│   ├── Pending_Approval/         # APPROVAL_*.md awaiting human review
│   ├── Approved/                 # Human-approved tasks (executor picks up)
│   ├── Rejected/                 # Rejected approvals (audit record)
│   ├── Done/                     # RESULT_*.md completed tasks
│   ├── Logs/                     # System logs
│   │   ├── activity.md          # Human-readable activity log
│   │   ├── cron.log             # Cron job output
│   │   ├── gmail.log            # Gmail watcher log
│   │   ├── linkedin.log         # LinkedIn generator log
│   │   ├── trigger.log          # Trigger script log
│   │   └── YYYY-MM-DD.json      # Structured JSON logs (daily)
│   ├── Briefings/               # CEO briefings and reports
│   ├── Templates/               # Reusable templates
│   ├── .obsidian/               # Obsidian workspace config
│   │   ├── workspace.json
│   │   ├── core-plugins.json
│   │   └── ...
│   ├── .pids/                   # Process ID files (optional)
│   ├── CLAUDE.md                # **CRITICAL**: Claude's instructions
│   ├── Company_Handbook.md      # Business rules, contacts, goals
│   ├── Dashboard.md             # Real-time status (auto-updated)
│   └── Business_Goals.md        # Business metrics targets
│
├── AI_Drop/                     # Optional: alternative drop folder
├── README.md                    # This file
├── Building Autonomous FTEs in 2026.md  # Original hackathon spec
```

**Key Points:**

1. **Skills are in ROOT `.claude/skills/`** - NOT in the vault. Claude Code reads skills from the project root's `.claude/skills/` directory. The vault does NOT have its own `.claude/skills/` folder.

2. **Vault is separate** - `AI_Employee_Vault/` is the Obsidian vault that acts as the state machine database (files as state). It contains `CLAUDE.md` which instructs Claude how to process tasks.

3. **Code vs Vault**:
   - `ai_employee_project/` = Python code (runs as daemons)
   - `AI_Employee_Vault/` = Task state (files that Claude reads/writes)
   - `.claude/skills/` = Claude's reasoning capabilities (middleware between code and vault)

4. **Three-layer architecture**:
   - **Eyes** = Python watchers (detect external events, create FILE_*)
   - **Brain** = Claude Code + skills (reason, classify, plan, draft)
   - **Hands** = Executor + MCP (execute approved actions)

5. **State machine flow**:
   ```
   Inbox → Needs_Action → (SIMPLE→Done, COMPLEX→Plans, SENSITIVE→Pending_Approval)
   Pending_Approval → [Human] → Approved → Executor → Done
   ```

16. Quick Reference

**Essential Commands**

```bash
# Start watchers (3 terminals)
cd ai_employee_project
uv run python watchers/filesystem_watcher.py
uv run python watchers/gmail_watcher.py
uv run python watchers/linkedin_generator.py

# Start executor
uv run python executor.py

# Trigger Claude manually (from vault!)
cd AI_Employee_Vault
claude --print "Process all FILE_* tasks in Needs_Action/"

# Or use trigger script
cd ai_employee_project
uv run python trigger.py

# Test Gmail auth
uv run python gmail_auth_test.py

# Run scheduled task manually
uv run python scheduled_tasks.py daily_briefing
```

**File Naming Conventions**

- `FILE_*.md` - Tasks in `Needs_Action/` (created by watchers)
- `PLAN_YYYYMMDD_HHMMSS.md` - Plans for COMPLEX tasks (created by planner)
- `APPROVAL_YYYYMMDD_HHMMSS.md` - Approval requests (created by approval-writer)
- `RESULT_YYYYMMDD_HHMMSS.md` - Completed tasks (created by executor)

**Frontmatter Schema**

All task files use YAML frontmatter:

```yaml
---
type: file_task | email_task | social_task | scheduled_task
source: filesystem | gmail | linkedin | scheduler
original_name: filename.md
created: 2025-03-30T12:34:56Z
status: needs_action | pending | approved | completed | failed
priority: low | normal | high | urgent
---
```

**Viewing Logs**

```bash
# Recent activity (human-readable)
tail -f AI_Employee_Vault/Logs/activity.md

# JSON logs (structured)
cat AI_Employee_Vault/Logs/$(date +%Y-%m-%d).json | jq .

# Specific watcher logs
tail -f AI_Employee_Vault/Logs/gmail.log
tail -f AI_Employee_Vault/Logs/linkedin.log
tail -f AI_Employee_Vault/Logs/trigger.log
```

**Verifying System Health**

```bash
# Check all Python processes are running
ps aux | grep -E "(filesystem_watcher|gmail_watcher|linkedin_generator|executor)"

# Check Needs_Action folder
ls -la AI_Employee_Vault/Needs_Action/

# Check Pending_Approval folder (should be reviewed regularly)
ls -la AI_Employee_Vault/Pending_Approval/

# Check Dashboard
cat AI_Employee_Vault/Dashboard.md

# Verify cron is installed
crontab -l
```

**Testing Workflow**

1. Set `DRY_RUN=true` in `.env`
2. Start all components
3. Drop a test file in `Inbox/`
4. Trigger Claude
5. Verify files appear in correct folders
6. Check logs for errors
7. Once confident, set `DRY_RUN=false`
8. Test with real Gmail or LinkedIn approval
9. Monitor logs during first real execution

**When Claude Processes Tasks**

Say one of these to Claude Code:
- "Process all tasks in the vault"
- "Process FILE_* tasks in Needs_Action/"
- "Run silver-vault-processor"

Claude will:
1. Read `CLAUDE.md` instructions
2. Check `Needs_Action/` for files
3. Call `classifier` skill on each task
4. Route to appropriate handler (executor/planner/approval-writer)
5. Update dashboard via `dashboard-updater`
6. Log all actions via `logger`

**Support Resources**

- `CLAUDE.md` - Detailed processing instructions for Claude
- `.claude/skills/<skill>/SKILL.md` - Individual skill documentation
- `AI_Employee_Vault/Logs/` - System logs (debug issues)
- `AI_Employee_Vault/Dashboard.md` - Real-time system status
- `Building Autonomous FTEs in 2026.md` - Original specification