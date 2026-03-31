---
name: silver-vault-processor
description: Process AI Employee Vault tasks for Silver Tier with full classification and routing. Replaces deprecated skills (email-reader, email-drafter, linkedin-post-drafter). Read tasks from Needs_Action/, use classifier to determine task type, then route to appropriate skill (executor for SIMPLE, planner for COMPLEX, approval-writer for SENSITIVE). Handle all source types: gmail, linkedin, filesystem, scheduler. Use whenever processing vault tasks or when user says "process vault", "handle tasks", or similar.
---

# Silver Vault Processing Workflow

This skill processes tasks following Silver Tier requirements with full skill integration and tier progression support.

**Working directory:** Uses `AI_EMPLOYEE_VAULT` environment variable or defaults to current working directory.

## Steps to Follow

### 1. Determine Vault Location
```bash
# Priority order:
# 1. AI_EMPLOYEE_VAULT environment variable
# 2. Current working directory (if it's a vault)
# 3. Fail with clear error message
```

If vault location cannot be determined:
- Output error and stop processing
- Do not guess or use default paths

### 2. Check for Tasks
- Use `Glob` or `ls` to list all files in `Needs_Action/`
- If folder is empty, output: "No tasks to process"
- If there are files, proceed to process each one

### 3. Process Each Task File

For each file found in `Needs_Action/`:

#### Step 3.1: Read Task File
- Read the entire file content
- Extract frontmatter (source, type, priority, etc.)
- Extract task description and instructions

#### Step 3.2: Use Classifier Skill
Call the **classifier** skill first for EVERY task:

**How to call classifier:**
```
Use the classifier skill to classify this task:
- Read the classifier skill instructions
- Apply classification rules to this task
- Return Task Type: SIMPLE | COMPLEX | SENSITIVE | APPROVAL_EXECUTION | PLAN_EXECUTION | SCHEDULED_TASK
```

**What classifier returns:**
```
Task Type: SIMPLE
```
or
```
Task Type: COMPLEX
```
or
```
Task Type: SENSITIVE
```

#### Step 3.3: Route Based on Classification

**If Task Type: SIMPLE**
- Call **executor** skill directly
- Pass task content to executor
- Executor will:
  - Process task directly
  - Create RESULT_ file in Done/
  - Log action via logger
  - Move original task to `Archive/Needs_Action_History/YYYY-MM-DD/` (archival)

**If Task Type: COMPLEX**
- Call **planner** skill
- Pass task content to planner
- Planner will:
  - Create PLAN_ file in Plans/
  - Include original task
  - Define steps and next actions
  - Log action via logger
  - Move original task to `Archive/Needs_Action_History/YYYY-MM-DD/` (archival)

**If Task Type: SENSITIVE**
- Call **approval-writer** skill
- Pass task content to approval-writer
- Approval-writer will:
  - Create APPROVAL_ file in Pending_Approval/
  - Include risk assessment
  - Log action via logger
  - Move original task to `Archive/Needs_Action_History/YYYY-MM-DD/` (archival)

**If Task Type: APPROVAL_EXECUTION**
- Call **executor** skill
- Pass approval file content
- Executor will:
  - Execute the approved action
  - Create RESULT_ file in Done/
  - Log action via logger
  - Move approval file to `Archive/Needs_Action_History/YYYY-MM-DD/` (archival)

**If Task Type: PLAN_EXECUTION**
- Call **executor** skill with plan context
- Pass Plan.md content
- Executor will:
  - Execute steps from plan
  - Create RESULT_ file in Done/
  - Log action via logger
  - Move plan file to `Archive/Needs_Action_History/YYYY-MM-DD/` (archival)

**If Task Type: SCHEDULED_TASK**
- Process based on task content:
  - Daily briefing: Generate and log summary
  - Health check: Verify system status and log
  - Other scheduled: Route via classification

### 4. Source-Specific Handling

#### Gmail Source Tasks (source: gmail)
Frontmatter format:
```yaml
---
type: email_task
source: gmail
from: sender@example.com
subject: Email Subject
received: 2026-03-27T10:00:00Z
---
```

Handling:
- Extract sender, subject, body/snippet
- Pass to classifier (same rules apply)
- Email-specific considerations:
  - Information request → likely SIMPLE
  - Action request → likely SENSITIVE (requires approval)
  - Problem report → likely COMPLEX

#### LinkedIn Source Tasks (source: linkedin)
Frontmatter format:
```yaml
---
type: social_task
source: linkedin
content_type: draft | post
created: 2026-03-27T10:00:00Z
---
```

Handling:
- Extract content and intent
- Pass to classifier
- LinkedIn-specific considerations:
  - Draft request → COMPLEX (create plan)
  - Post request → SENSITIVE (require approval)

#### Filesystem Source Tasks (source: filesystem)
Frontmatter format:
```yaml
---
type: file_task
source: filesystem
created: 2026-03-27T10:00:00Z
---
```

Handling:
- Read file content directly
- Pass to classifier
- No special processing needed

#### Scheduler Source Tasks (source: scheduler)
Frontmatter format:
```yaml
---
type: scheduled_task
source: scheduler
task_type: daily_briefing | health_check | other
created: 2026-03-27T10:00:00Z
---
```

Handling:
- Extract task type from frontmatter
- Pass to classifier
- Consider SCHEDULED_TASK classification

### 5. Update Activity Log

After processing each task:
- Call **logger** skill with:
  - Action label based on result
  - File processed
  - Output file location
  - Brief details

### 6. Update Dashboard

After processing ALL tasks:
- Call **dashboard-updater** skill
- Update Dashboard.md with:
  - Current folder counts
  - Recent activity
  - System status
  - Alerts (if any)

## Important Rules

**DO:**
- Process only files from Needs_Action/
- Call classifier skill FIRST for every task
- Route based on classifier output
- Handle all source types (gmail, linkedin, filesystem, scheduler)
- Use environment variable for vault location
- Log all actions via logger skill
- Update dashboard after processing all tasks

**DO NOT:**
- Skip classifier (mandatory first step)
- Hard-code vault path
- Assume task type without classification
- Execute sensitive tasks without approval
- Access Gmail/LinkedIn APIs directly (use task content only)
- Process files from Inbox/ (watcher handles this)

## Skill Chaining Pattern

```
Task → Classifier → [Route Decision]
                        ├─ SIMPLE → Executor → Logger → Done
                        ├─ COMPLEX → Planner → Logger → Done
                        ├─ SENSITIVE → Approval-Writer → Logger → Pending_Approval → (Human) → Approved → Executor → Logger → Done
                        ├─ APPROVAL_EXECUTION → Executor → Logger → Done
                        └─ SCHEDULED_TASK → [Special Handling]
```

## Error Handling

### Classifier Failures
- If classifier skill fails or returns unexpected result:
  - Default to COMPLEX (safest)
  - Log classification error to logger
  - Proceed with planner route

### Skill Execution Failures
- If any called skill fails:
  - Log failure to logger
  - Leave task in Needs_Action/ for retry
  - Do not mark as Done
  - Continue to next task

### Vault Location Errors
- If vault path cannot be determined:
  - Output clear error message
  - Suggest setting AI_EMPLOYEE_VAULT
  - Stop processing immediately

## Naming Rules

For output files created by this skill:
- None (this skill doesn't create output files)
- Routes to other skills that handle file creation

## Integration Notes

**Works with:**
- classifier skill (mandatory first step)
- executor skill (SIMPLE, APPROVAL_EXECUTION, PLAN_EXECUTION)
- planner skill (COMPLEX)
- approval-writer skill (SENSITIVE)
- logger skill (called after each action)
- dashboard-updater skill (called after all tasks)

**Replaces:**
- process-vault skill (Bronze-only, no integration)
- email-reader skill (deprecated)
- email-drafter skill (deprecated)
- linkedin-post-drafter skill (deprecated)

**Enables:**
- Bronze → Silver tier progression
- Full source type handling
- Proper skill integration
- Tiered execution workflow

## Example Invocation

```
User: "Process all tasks in the vault"

1. silver-vault-processor reads Needs_Action/
2. For each task:
   a. Call classifier
   b. Route based on Task Type
   c. Call appropriate skill
3. Call dashboard-updater
4. Report summary to user
```

## Reference

- Building Autonomous FTEs in 2026.md: Section 3 (Silver Tier)
- Building Autonomous FTEs in 2026.md: Section 2B (Reasoning)
- Company_Handbook.md: Silver Mode rules
- classifier/SKILL.md: Classification rules
- executor/SKILL.md: Execution patterns
- planner/SKILL.md: Planning structure
- approval-writer/SKILL.md: Approval format
