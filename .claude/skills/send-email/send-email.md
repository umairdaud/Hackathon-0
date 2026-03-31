---
name: send-email
description: Send emails using Gmail MCP after human approval. This skill handles email sending when an approved email reply/draft appears in Approved/ folder. Use when user says "send email" or when processing an approved email task.
---

# Send Email Skill

This skill sends emails using Gmail MCP after human approval has been granted. It follows the Silver Tier human-in-the-loop pattern for sensitive external actions.

**Working directory:** `/mnt/d/Q4 - Updated/Hackathons/Hackathon 0/Bronze/AI_Employee_Vault`

## When to use

- When an approved email file appears in `Approved/` folder
- When user says "send this email" or "reply to email"
- When processing approved email tasks in the Silver workflow

## Steps to follow

### 1. Locate approved email
- Use `Glob` to find files in `Approved/` matching pattern: `APPROVED_EMAIL_*.md` or `APPROVAL_EMAIL_*.md`
- Select the file to process (usually the most recent one not yet processed)

### 2. Read the approved file
- Read the full content of the approved file
- Extract:
  - Original task details
  - Email recipient (to:)
  - Email subject
  - Email body/content
  - Any attachments or additional instructions

### 3. Extract email details
Parse the approved file to find the email information:

**Look for:**
- `to:` or `recipient:` field
- `subject:` field
- `body:` or content section
- Original email thread ID if replying

**Extract:**
- **Recipient:** Email address to send to
- **Subject:** Email subject line
- **Body:** Email content (plain text or markdown)
- **Original Message ID:** For threading/replies (optional)

### 4. Use Gmail MCP to send

**Step 4a: Check if Email MCP is available**
- Verify Email MCP server is configured and accessible
- Check if Gmail send scope is available

**Step 4b: Execute email sending via MCP**
Use Email MCP to:
1. Get Gmail service with authenticated credentials
2. Construct email message:
   - From: authenticated user email
   - To: recipient address
   - Subject: subject line
   - Body: email content
3. Send the email
4. Capture the message ID from response

**MCP Call Structure:**
```json
{
  "method": "gmail.send",
  "params": {
    "to": "recipient@example.com",
    "subject": "Email Subject",
    "body": "Email content here...",
    "thread_id": "original_thread_id" // optional, for replies
  }
}
```

### 5. Log the email
Create or update `Logs/email_sent.json`:

```json
{
  "<approved_filename>": {
    "timestamp": "<ISO-8601 timestamp>",
    "message_id": "<gmail_message_id>",
    "to": "recipient@example.com",
    "subject": "Email Subject",
    "status": "sent",
    "body_preview": "<first 100 chars of body>"
  }
}
```

### 6. Create result file
Create `Done/RESULT_<original_filename>.md` with:

```markdown
---
type: email_result
original_task: <original_filename>
message_id: <gmail_message_id>
sent_at: <ISO-8601 timestamp>
status: success
---

# Email Sent Result

Email successfully sent via Gmail.

## Details
- **Message ID:** `<message_id>`
- **Sent at:** `<timestamp>`
- **Recipient:** `<to>`
- **Subject:** `<subject>`

## Email Content
<The actual content that was sent>
```

### 7. Move approved file to Done
- Move the original approved file from `Approved/` to `Done/`
- This indicates the email has been processed

### 8. Update Dashboard
- Update `Dashboard.md` with the email sending activity
- Increment "Emails Sent" counter if it exists

## Important rules

**DO:**
- Only send emails that have been approved (moved to `Approved/`)
- Use Email MCP for actual Gmail API calls
- Log all sent emails to `Logs/email_sent.json`
- Create result file in `Done/`
- Move approved file to `Done/` after processing
- Use proper Gmail message format
- Extract and verify message ID from response

**DO NOT:**
- Send emails that haven't been approved
- Send emails directly without MCP
- Skip authentication or authorization checks
- Delete the approved file without creating result
- Modify email content without permission
- Send to recipients not in approval file

## Error handling

If sending fails:
1. Log the error with full details in `Logs/email_sent.json`
2. Create `Done/RESULT_<original_filename>_FAILED.md` with error details
3. Keep approved file in `Approved/` so it can be retried
4. Inform user of the failure

## Email formats supported

### Plain text email
```
to: recipient@example.com
subject: Hello

This is the email body.
```

### Markdown email (will be converted)
```markdown
to: recipient@example.com
subject: Project Update

# Update
Here are the details:
- Item 1
- Item 2
```

### Email reply (threading)
Include original message ID to thread the reply:
```markdown
to: sender@example.com
subject: Re: Original Subject
thread_id: <original_message_id>

Here is my reply...
```

## Configuration

Required environment variables (in `.env`):
```bash
GMAIL_CLIENT_ID=your_client_id
GMAIL_CLIENT_SECRET=your_client_secret
# Token is auto-managed via token.json
```

MCP server for email sending must be configured:
```json
{
  "mcpServers": {
    "email": {
      "command": "node",
      "args": ["/path/to/email-mcp/index.js"],
      "env": {
        "GMAIL_CREDENTIALS": "/path/to/credentials.json"
      }
    }
  }
}
```

**Note:** You may need to create or configure an Email MCP server if one doesn't exist. Common options:
- `@modelcontextprotocol/server-gmail` (if available)
- Custom email MCP using Gmail API

## Example invocation

`/send-email` – processes approved email and sends via Gmail

## Notes

- This skill implements Silver Tier requirement for sending emails via MCP
- Always requires human approval via Approved/ folder
- Uses Gmail MCP for actual API calls
- Logs all sent emails for audit trail
- Supports threading/replies via message ID
- Requires Gmail API send scope: `https://www.googleapis.com/auth/gmail.send`
