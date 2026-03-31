---
name: email-drafter
description: [DEPRECATED - Use silver-vault-processor for consistent workflow] Draft a reply or new email based on a gmail task. Always routes through approval — never sends directly.
---

# Skill: Email Drafter

## When to Use
When a Gmail task has been classified as SENSITIVE because it requires sending or replying to an email.

## What to Do

1. Read the original email content from the FILE_* file
2. Understand what response is needed
3. Draft a professional, clear reply
4. Write an approval request to Pending_Approval/ — never send directly

## Never
- Never send email directly
- Never call Gmail API
- Never use Playwright MCP without approval
- This skill only drafts — execution happens after human approves

## Draft Quality Rules

- Professional and polite tone
- Match the formality level of the incoming email
- Be concise — do not over-explain
- Include all necessary information in one reply
- End with a clear call to action or closing

## Output Format

Create file: `Pending_Approval/APPROVAL_YYYYMMDD_HHMMSS.md`

```
---
type: approval_request
action: email_reply
source: <original_name from FILE_* frontmatter>
to: <sender email from task>
subject: Re: <original subject>
created: <ISO timestamp>
risk_level: high
status: pending
---

# Email Reply Approval Required

## Original Email
From: <sender>
Subject: <subject>

<original email content>

## Proposed Reply

To: <sender email>
Subject: Re: <subject>

<full draft reply text here>

## To Approve
Move this file to: Approved/
Claude will then send via email MCP or Gmail web via Playwright MCP.

## To Reject
Move this file to: Rejected/
```

## After Approval

When the approval file is moved to Approved/:
Claude reads it, extracts the reply content, and sends via MCP.
