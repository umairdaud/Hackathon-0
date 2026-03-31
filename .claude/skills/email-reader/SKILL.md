---
name: email-reader
description: [DEPRECATED - Use silver-vault-processor for consistent workflow] Read and understand email task files created by the Gmail watcher. Extract sender intent, classify urgency, and prepare a structured understanding of the email for further processing.
---

# Skill: Email Reader

## When to Use
When processing a FILE_* task where frontmatter contains `source: gmail`.

## What to Do

1. Read the full FILE_* content
2. Extract: sender, subject, body/snippet
3. Identify the sender's intent — what do they want?
4. Assess urgency from subject and content
5. Determine what type of response or action is needed
6. Pass this understanding to the classifier

## Intent Categories

- **Information request** — sender wants an answer or explanation → likely SIMPLE
- **Action request** — sender wants something done (send, create, schedule) → likely SENSITIVE
- **Problem report** — sender has an issue needing investigation → likely COMPLEX
- **Acknowledgment** — sender confirming something, no response needed → SIMPLE

## Output for SIMPLE Gmail Tasks

Write to `Done/RESULT_<original_name>.md`:

```
---
type: result
source: gmail
original_task: <original_name>
created: <timestamp>
---

# Email Response

## From
<sender>

## Subject
<subject>

## Response Draft
<the response content — ready for human to send manually or via MCP after approval>
```

## Rules

- Never access Gmail API
- Never fetch the original email again
- FILE_* content is the only source of truth
- If body is empty or snippet only — work with what is available
- If intent is unclear → classify as COMPLEX and create a plan asking for clarification
