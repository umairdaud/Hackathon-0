---
name: linkedin-post
description: Handle LinkedIn post tasks including drafting and posting with approval workflow. Use for FILE_* tasks with source: linkedin. Integrates with classifier, approval-writer, and executor skills. Uses Playwright MCP for posting. Supports both draft creation (COMPLEX) and post requests (SENSITIVE) with proper approval flow.
---

# LinkedIn Post Skill

This skill handles LinkedIn-related tasks following Silver Tier requirements with full skill integration.

**Working directory:** Uses `AI_EMPLOYEE_VAULT` environment variable or defaults to current working directory.

## When to Use
- For tasks with `source: linkedin` in frontmatter
- When user wants to create LinkedIn post drafts
- When user wants to post LinkedIn content
- When processing LinkedIn tasks from Needs_Action/

## Task Classification

LinkedIn tasks should be classified by the **classifier** skill into:

- **COMPLEX** - User wants a draft created (raw content, notes, "draft this")
- **SENSITIVE** - User wants final content posted (polished post, "post this")

## Steps to Follow

### 1. Read Task File
- Read entire file content from Needs_Action/
- Extract frontmatter (source, type, content_type, etc.)
- Extract task content and instructions

### 2. Determine Intent

#### Scenario A: Draft Request (COMPLEX)
**Indicators:**
- Content is rough notes, bullet points, or outline
- Task says "draft this", "create post", "write post"
- User provides ideas or raw content

**Action:**
- Create a polished LinkedIn post draft
- Store in Plans/ as PLAN_ file
- Follow drafting rules below

#### Scenario B: Post Request (SENSITIVE)
**Indicators:**
- Content is a complete, polished post
- Task says "post this", "publish this", "send to LinkedIn"
- Content is ready for publication

**Action:**
- Call **approval-writer** skill with posting details
- Do not execute posting directly
- Wait for human approval

### 3. Scenario A Output - Plans/PLAN_YYYYMMDD_HHMMSS.md

```yaml
---
type: plan
action: linkedin_post_draft
created: <ISO timestamp>
original_task: <original_name>
status: draft_ready
---

# LinkedIn Post Draft

## Original Request
<what was provided — raw content, notes, or ideas>

## Proposed Post Content

<the full polished post text — ready to copy>
```

## Post Details
- Character count: <count>
- Tone: Professional
- Call to action: <describe it or "None">

## Next Action
Review the proposed post content above.
If satisfied, create a new task with final content in Needs_Action/
to trigger approval and posting workflow.
```

### 4. Scenario B Output - via Approval Writer

For post requests, call **approval-writer** skill with:

- Action type: `linkedin_post`
- Exact post content
- Platform: LinkedIn
- Risk level: high (social media is public and permanent)
- Expected outcome: Post will be published to LinkedIn

The approval-writer will create:
- File in Pending_Approval/APPROVAL_*.md
- Include full post content for review
- Instructions for approval/rejection

After approval, **executor** skill will:
- Use Playwright MCP to navigate to LinkedIn
- Log in using session cookies
- Create new post
- Paste the approved content
- Publish the post
- Log action via logger skill
- Move approval file to Done/

## Post Writing Rules (for Draft Scenario)

- Professional tone appropriate for business audience
- Clear value proposition for the reader
- Maximum 1300 characters (LinkedIn limit is 3000, but 1300 is optimal)
- End with a question or clear call to action
- Limited emoji use (0-2 maximum)
- No generic AI-sounding phrases:
  - "In today's fast-paced world..."
  - "In this digital age..."
  - "As we navigate..."
- Specific and direct — real insights and value only
- Use bullet points or numbered lists for readability
- Include relevant hashtags (2-5 maximum)

## Post Structure Template

```markdown
[Hook - first line grabs attention]

[Main value proposition - what reader gains]

[Supporting details - bullet points or short paragraphs]

[Call to action or engaging question]

#hashtags
```

## Quality Checklist

Before finalizing any draft:

- [ ] First line is compelling and grabs attention
- [ ] Content provides clear value to reader
- [ ] Character count under 1300
- [ ] Call to action is clear
- [ ] Emoji use is minimal (0-2)
- [ ] No generic AI-sounding phrases
- [ ] Tone is professional but authentic
- [ ] Hashtags are relevant and limited (2-5)
- [ ] Post is specific, not vague

## Playwright MCP Integration

When executor posts to LinkedIn, it uses:

```bash
# Navigate to LinkedIn
mcp__playwright__playwright_navigate --url "https://www.linkedin.com"

# Locate post creation box
mcp__playwright__playwright_click --selector "[data-test-id='start-post']"

# Fill post content
mcp__playwright__playwright_fill --selector "[role='textbox']" --value "<post content>"

# Click post button
mcp__playwright__playwright_click --selector "[data-test-id='post-button']"
```

## Error Handling

### Classification Failures
- If intent is unclear between draft and post:
  - Default to draft (safer)
  - Create PLAN_ file
  - Note in plan that clarification needed

### Playwright Failures
- If LinkedIn login fails:
  - Log error to logger
  - Do not retry automatically
  - Alert human to check session

- If post fails to publish:
  - Log error to logger
  - Leave approval file in Pending_Approval/
  - Alert human for manual posting

### Approval Rejections
- If post is rejected:
  - Move approval file to Rejected/
  - Log rejection to logger
  - Do not create new post without new task

## Important Rules

**DO:**
- Process only files from Needs_Action/ with source: linkedin
- Use classifier to determine draft vs post intent
- Create drafts in Plans/ for COMPLEX classification
- Use approval-writer for SENSITIVE classification
- Follow all post writing quality rules
- Use Playwright MCP only after approval
- Log all actions via logger skill

**DO NOT:**
- Post to LinkedIn without approval
- Skip classifier when determining intent
- Access LinkedIn API directly
- Create posts from templates without review
- Use generic AI phrases
- Overuse hashtags or emoji

## Integration Notes

**Works with:**
- classifier skill (mandatory first step)
- approval-writer skill (for SENSITIVE/post tasks)
- executor skill (for posting after approval)
- logger skill (called after each action)

**Replaces:**
- linkedin-post-drafter skill (deprecated)

**Enables:**
- Full LinkedIn workflow for Silver tier
- Draft creation with human review
- Approval-based posting with Playwright MCP

## Skill Chaining Pattern

```
LinkedIn Task → Classifier → [Intent Decision]
                                    ├─ Draft Request → Create Plan → Logger → Done
                                    └─ Post Request → Approval-Writer → Logger → Pending_Approval
                                                                             ↓
                                                                         (Human Approval)
                                                                             ↓
                                                                      Approved → Executor (Playwright) → Logger → Done
```

## Reference

- Building Autonomous FTEs in 2026.md: Section 3 (Silver Tier - LinkedIn integration)
- Building Autonomous FTEs in 2026.md: Section 2C (Action - MCP servers)
- silver-vault-processor/SKILL.md: Workflow pattern and skill integration
- approval-writer/SKILL.md: Approval file format
- executor/SKILL.md: Execution and Playwright MCP usage
