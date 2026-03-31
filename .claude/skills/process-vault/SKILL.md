---
name: process-vault
description: Process AI Employee Vault tasks for Bronze Tier with proper skill integration. Read tasks from Needs_Action/, use classifier skill first, then route to appropriate handling (simple direct answer, explainer capability, summarizer capability, or formatter capability). Supports tier progression to Silver/Gold. Use whenever you need to process tasks from vault or when user says "process vault", "process tasks", or similar.
---

# Bronze Vault Processing Workflow

This skill processes tasks following Bronze Tier requirements with proper skill integration and tier progression support.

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

### 2. Check for Tasks in Needs_Action

- Use `Glob` or `ls` to list all files in `Needs_Action/`
- If folder is empty, output: "No tasks to process"
- If there are files, proceed to process each one

### 3. Process Each Task File

For each file found in `Needs_Action/`:

#### Step 3.1: Read Task File
- Read the entire file content
- Extract frontmatter (source, type, priority, etc.)
- Extract task description and instructions

#### Step 3.2: Use Classifier Skill (MANDATORY)

Call the **classifier** skill FIRST for EVERY task:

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

#### Step 3.3: Determine Task Intent and Capability

Read task content to understand what's needed:

**Task Type Intents:**

| Intent | Example | Approach |
|--------|---------|-----------|
| Explain concept | "What is X?", "How does Y work?" | Explainer capability |
| Summarize content | "Summarize this document", "What's the main point?" | Summarizer capability |
| Format/convert | "Convert to CSV", "Format as markdown" | Formatter capability |
| Direct answer | "What's 2+2?", "List the files" | Direct response |
| Execute action | "Send this email", "Post to LinkedIn" | Route via classification |

#### Step 3.4: Route Based on Classification

**If Task Type: SIMPLE**
- Determine intent (explain, summarize, format, or direct answer)
- Apply appropriate capability:
  - **Explainer**: Clear, concise explanation of concept
  - **Summarizer**: Brief summary of provided content
  - **Formatter**: Convert/restructure content as requested
  - **Direct**: Answer question or perform simple task directly
- Create RESULT_ file in Done/ with the response (do NOT modify original)
  - Use format: `RESULT_<original_name>.md`
  - Include frontmatter: type, original_task, status, completed timestamp
  - Place response in markdown body
- Keep responses short and clear
- Move original task to `Archive/Needs_Action_History/YYYY-MM-DD/`
- Log action via logger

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
- Process based on task_type:
  - **daily_briefing**: Generate summary and log
  - **health_check**: Verify status and log
  - **weekly_audit**: Create audit report
  - **ceo_briefing**: Generate Monday Morning CEO Briefing (Gold tier)
- Log action via logger

### 4. Internal Capabilities

These are built-in capabilities (not separate skills):

#### Explainer Capability
**When to use:** Task asks for explanation, definition, or clarification

**How:**
- Understand the concept being asked about
- Provide clear, concise explanation
- Use examples if helpful
- Keep it brief unless asked for detail

**Example:**
```
Task: "What is Model Context Protocol?"

Response:
Model Context Protocol (MCP) is a standardized protocol for AI assistants to
connect to external tools and data sources. It enables LLMs to safely
interact with databases, APIs, and services while maintaining clear
boundaries and security.
```

#### Summarizer Capability
**When to use:** Task asks to summarize content

**How:**
- Read provided content
- Identify main points
- Create brief summary
- Preserve key information
- Keep it under 50% of original length

**Example:**
```
Task: "Summarize this document..."

Response:
[Document Summary]
This document explains the Bronze, Silver, and Gold tier requirements
for the AI Employee hackathon. Key points include:
- Bronze: Basic vault processing with simple tasks
- Silver: Email/LinkedIn integration with approval workflow
- Gold: Full automation with CEO Briefing and accounting
```

#### Formatter Capability
**When to use:** Task asks to convert or format content

**How:**
- Read input content
- Apply requested format (CSV, markdown, JSON, etc.)
- Preserve all data
- Ensure valid output format
- Return formatted result

**Example:**
```
Task: "Convert this list to CSV format"

Input:
- Item 1: Apple
- Item 2: Banana
- Item 3: Cherry

Response:
item,name
1,Apple
2,Banana
3,Cherry
```

#### Direct Response Capability
**When to use:** Task can be answered directly

**How:**
- Understand the question or request
- Provide direct answer
- Keep it minimal
- No unnecessary explanation

**Example:**
```
Task: "What's 7 x 8?"

Response:
56
```

### 5. Source-Specific Handling

#### Gmail Source Tasks (source: gmail)
- Extract sender, subject, body/snippet from frontmatter
- Pass to classifier
- No special processing needed for Bronze tier

#### LinkedIn Source Tasks (source: linkedin)
- Extract content and intent from frontmatter
- Pass to classifier
- No special processing needed for Bronze tier

#### Filesystem Source Tasks (source: filesystem)
- Read file content directly
- Pass to classifier
- Use standard capabilities

#### Scheduler Source Tasks (source: scheduler)
- Extract task_type from frontmatter
- Pass to classifier (will identify as SCHEDULED_TASK)
- Handle based on scheduled task type

### 6. Update Activity Log

After processing each task:
- Call **logger** skill with:
  - Action label based on result
  - File processed
  - Output file location
  - Brief details

### 7. Update Dashboard (Bronze) or Delegate (Silver+)

**For Bronze Tier:**
- Call **dashboard-updater** skill
- Update Dashboard.md with:
  - Current folder counts
  - Recent activity
  - System status
  - Alerts (if any)

**For Silver/Gold Tier:**
- Call **silver-vault-processor** skill
- Let it handle full skill integration
- This skill supports all Silver features

## Important Rules

**DO:**
- Process only files from Needs_Action/
- Call classifier skill FIRST for every task
- Use appropriate internal capability based on task intent
- Create separate RESULT_ file for SIMPLE tasks (do NOT append to original)
- Keep responses short and clear
- Move original tasks to Archive/Needs_Action_History/YYYY-MM-DD/
- Log actions in activity.md
- Use environment variable for vault location
- Support tier progression (Bronze → Silver → Gold)

**DO NOT:**
- Skip classifier (mandatory first step)
- Hard-code vault path
- Create references to non-existent Explainer/Summarizer/Formatter skills
- Assume task type without classification
- Create Plan.md files for SIMPLE tasks
- Use approval workflows for SIMPLE tasks
- Overwrite original task content

## Bronze vs Silver vs Gold Modes

**Bronze Mode (Current):**
- Direct execution for SIMPLE tasks
- Basic capabilities (explainer/summarizer/formatter/direct)
- Creates separate RESULT_ files (not appended)
- Proper archival to Archive/
- No approval workflow
- Inbox → Needs_Action → Done (results) + Archive (originals)

**Silver Mode (Future):**
- Use silver-vault-processor instead
- Full skill integration
- Approval workflow for SENSITIVE
- Planner for COMPLEX tasks
- Executor for all external actions
- Same archival pattern

**Gold Mode (Future):**
- All Silver features plus:
- Monday Morning CEO Briefing
- Accounting integration (Odoo)
- Multi-platform social media
- Advanced analytics

## Output Format for SIMPLE Tasks

When Task Type: SIMPLE and action is direct answer:

Create RESULT_ file in Done/:

```markdown
---
type: result
original_task: <original_name>
created: <timestamp>
---

# Response

<your answer here>
```

## Example Invocation

```
User: "Process all tasks in the vault"

1. process-vault reads Needs_Action/
2. For each task:
   a. Call classifier
   b. Route based on Task Type
   c. For SIMPLE: Use internal capability
   d. For COMPLEX: Call planner
   e. For SENSITIVE: Call approval-writer
3. Call logger after each action
4. Report summary to user
```

## Tier Progression

This skill is designed to enable tier progression:

**Bronze:** Use this skill directly for basic task processing
**Silver:** Use silver-vault-processor instead (includes approval workflow)
**Gold:** Add CEO Briefing, accounting, and social media skills

## Reference

- Building Autonomous FTEs in 2026.md: Section 3 (Bronze Tier)
- Building Autonomous FTEs in 2026.md: Section 3 (Silver Tier)
- Building Autonomous FTEs in 2026.md: Section 3 (Gold Tier)
- Company_Handbook.md: Bronze and Silver mode rules
- classifier/SKILL.md: Classification rules
- planner/SKILL.md: Planning structure
- approval-writer/SKILL.md: Approval format
- logger/SKILL.md: Logging format
- executor/SKILL.md: Execution patterns
