---
name: linkedin-post-drafter
description: [DEPRECATED - Use create-linkedin-post for consistent workflow] Draft a LinkedIn post from content dropped into the system. Creates a plan with the draft for human review. After review, a separate approval triggers actual posting via Playwright MCP. Use for FILE_* tasks with source: linkedin.
---

# Skill: LinkedIn Post Drafter

## When to Use
When a FILE_* task has `source: linkedin` and the task is classified as COMPLEX (drafting) or SENSITIVE (posting).

## Two Scenarios

### Scenario A — Draft Requested (COMPLEX)
User dropped raw content or an idea. They want a polished post drafted for review.
→ Create a plan in Plans/ with the draft included.

### Scenario B — Post Requested (SENSITIVE)
User dropped final content ready to post.
→ Create an approval request in Pending_Approval/. After approval, Claude uses Playwright MCP to post.

## How to Identify the Scenario

- If content is rough notes, bullet points, or says "draft this" → Scenario A
- If content is a complete, polished post → Scenario B
- If unclear → default to Scenario A (safer)

## Scenario A Output — Plans/PLAN_YYYYMMDD_HHMMSS.md

```
---
type: plan
action: linkedin_post_draft
created: <timestamp>
original_task: <original_name>
status: draft_ready
---

# LinkedIn Post Draft

## Original Request
<what was dropped — the raw content or idea>

## Proposed Post Content

<the full polished post text — ready to copy>

---

## Post Details
- Character count: <count>
- Tone: Professional
- Call to action: <describe it or write "None">

## Next Action
Review the proposed post content above.
If satisfied, drop the final text as a new file in AI_Drop/linkedin/
to trigger the approval and posting workflow.
```

## Scenario B Output — Pending_Approval/APPROVAL_YYYYMMDD_HHMMSS.md

```
---
type: approval_request
action: linkedin_post
source: <original_name from FILE_* frontmatter>
created: <timestamp>
risk_level: high
status: pending
---

# LinkedIn Post Approval Required

## Post Content

<exact post text that will be published>

## Post Details
- Character count: <count>
- Platform: LinkedIn
- Visibility: Public

## To Approve
Move this file to: Approved/
Claude will then post via Playwright MCP.

## To Reject
Move this file to: Rejected/
```

## Post Writing Rules (for Scenario A)

- Professional tone
- Clear value for the reader
- Maximum 1300 characters
- End with a question or call to action
- No emoji overuse — 0 to 2 maximum
- No generic AI-sounding phrases ("In today's fast-paced world...")
- Specific and direct — real insights only
