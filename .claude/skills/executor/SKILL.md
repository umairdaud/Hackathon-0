---
name: executor
description: Execute approved tasks from Pending_Approval/ or SIMPLE tasks directly. Use when a task file is in Approved/ folder or after classification identifies a SIMPLE task that needs direct execution. Handles MCP calls for external actions like email sending, LinkedIn posting, and file operations.
---

# Skill: Executor

## When to Use

1. **For Approved tasks**: When a task file appears in the `Approved/` folder
2. **For SIMPLE tasks**: After classifier identifies a task as SIMPLE and requires execution
3. **For plan execution**: When executing steps from a Plan.md file

## What to Do

### Step 1: Read and Understand Task
Read the task file completely to understand what action is required:
- Check frontmatter for action type
- Identify any parameters (recipients, content, paths, etc.)
- Determine if MCP call is needed

### Step 2: Check Execution Mode

**DEV_MODE Check** (MANDATORY for security):
- If `AI_EMPLOYEE_DEV_MODE=true` environment variable is set:
  - Log "WOULD EXECUTE" instead of executing
  - Create RESULT_ file with dry_run: true
  - Do NOT call any external APIs or MCP servers
  - Return success without actual execution

**DRY_RUN Check** (MANDATORY for testing):
- If task has `dry_run: true` in frontmatter or --dry-run flag is set:
  - Same behavior as DEV_MODE
  - Log intended action without execution
  - Return success

### Step 3: Execute Based on Action Type

#### For Email Actions (action: email_send, email_reply)
1. Extract: recipient, subject, body, attachments
2. Call Email MCP server:
   - If `GMAIL_MCP_URL` is set, use email MCP
   - Otherwise, use Playwright MCP to navigate to Gmail web interface
3. Handle result:
   - Success: Create RESULT_ file with success status
   - Failure: Create RESULT_ file with error details

#### For LinkedIn Actions (action: linkedin_post)
1. Extract: post content, visibility settings
2. Call Playwright MCP:
   - Navigate to LinkedIn
   - Login (using session from `LINKEDIN_SESSION_PATH`)
   - Create new post with content
   - Post content
3. Handle result:
   - Success: Log to `Logs/linkedin_approved_posts.json`
   - Create RESULT_ file with post URL
   - Failure: Create RESULT_ file with error details

#### For File Operations (action: file_create, file_update, file_delete)
1. Extract: file path, content, operation type
2. Use File System MCP or built-in tools:
   - Create: Write new file
   - Update: Edit existing file
   - Delete: Remove file (with confirmation)
3. Handle result:
   - Success: Create RESULT_ file
   - Failure: Create RESULT_ file with error

#### For Generic SIMPLE Tasks
1. Execute the requested action directly
2. Create RESULT_ file with output
3. Move original task to Done/

### Step 4: Create Result File

**Output File Format:**

Create `Done/RESULT_<original_name>.md`:

```markdown
---
type: result
original_task: <original_name>
action: <action_type>
created: <ISO timestamp>
executed: <ISO timestamp>
result: <success|failed>
dry_run: <true|false>  # Only if in DEV_MODE or --dry-run
---

# Execution Result

## Action Performed
<description of what was executed>

## Outcome
<success or failure details>

## Details
<any additional information>
```

### Step 5: Log Execution

Call the **logger** skill with:
- Action type: EXECUTED (for approved tasks) or COMPLETED (for simple tasks)
- File processed: Original task name
- Output file: RESULT_<original_name>.md
- Details: Brief description of execution

## Never

- Never execute without reading full task file
- Never execute in DEV_MODE or --dry-run (log only)
- Never skip logging after execution
- Never create RESULT_ files with arbitrary names (use original_name)
- Never execute sensitive tasks without Approved/ folder placement

## Error Handling

### MCP Connection Failures
- Retry up to 3 times with exponential backoff
- Log each attempt to logger
- If all retries fail, create RESULT_ with error details

### Execution Failures
- Create RESULT_ file with:
  - Error message
  - Attempt count
  - Suggested next action
- Log failure to logger
- Do NOT automatically retry approval workflow

### Validation Errors
- If task file is invalid or missing required fields:
  - Create RESULT_ file explaining the error
  - Do NOT attempt execution
  - Log to logger

## Security Rules

1. **DEV_MODE is mandatory check** (Section 6.2)
   - Always check `AI_EMPLOYEE_DEV_MODE` environment variable
   - If true, prevent all external actions
   - Log "WOULD EXECUTE" instead

2. **Dry-run is mandatory** (Section 6.2)
   - Support --dry-run flag for all actions
   - In dry-run, log intent without execution
   - Flag result files with dry_run: true

3. **Credential protection** (Section 6.1)
   - Never read credentials from task files
   - Use environment variables only:
     - `GMAIL_API_KEY`
     - `LINKEDIN_SESSION_PATH`
     - `BANK_API_TOKEN`
   - Reference secrets manager guidance in documentation

## MCP Integration Patterns

### Email MCP Call Pattern
```bash
# If using email MCP server
mcp_email_send --to "recipient@example.com" \
  --subject "Invoice #123" \
  --body "Invoice attached"
```

### Playwright MCP Call Pattern
```javascript
// For LinkedIn posting
await playwright.navigate('https://linkedin.com');
await playwright.fill('[data-test="post-composer-textarea]', postContent);
await playwright.click('[data-test="post-composer-button"]');
```

## Output Rules

1. **Naming is mandatory**: RESULT_<original_name>.md
2. **Always create RESULT_ file**: Never just modify original
3. **Always log**: Call logger skill after every execution
4. **ISO timestamps only**: Use YYYY-MM-DDTHH:MM:SSZ format
5. **Dry-run flags**: Always include if in DEV_MODE or --dry-run

## Examples

### Example 1: Execute Approved Email Task
```markdown
Input: Approved/APPROVAL_EMAIL_client_a.md

---
type: approval_request
action: email_send
to: client_a@example.com
subject: January 2026 Invoice
body: Please find attached invoice...
---

Output: Done/RESULT_EMAIL_client_a.md

---
type: result
original_task: EMAIL_client_a.md
action: email_send
executed: 2026-03-27T15:30:00Z
result: success
---

# Execution Result
Email sent to client_a@example.com via Email MCP.
```

### Example 2: SIMPLE Task Execution
```markdown
Input: Needs_Action/FILE_summarize_doc.md

---
type: file_task
source: filesystem
---

Summarize this document...

Output: Done/RESULT_FILE_summarize_doc.md

---
type: result
original_task: FILE_summarize_doc.md
action: direct_response
executed: 2026-03-27T15:30:00Z
result: success
---

# Execution Result
Document summarized successfully. See response above.
```

## Reference

- Building Autonomous FTEs in 2026.md: Section 2C (MCP Integration)
- Building Autonomous FTEs in 2026.md: Section 6 (Security & Privacy)
- Company_Handbook.md: Execution rules and approval workflow
