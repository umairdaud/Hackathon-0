---
name: create-linkedin-post
description: Create engaging LinkedIn post content about business topics. Read Business_Goals.md and Company_Handbook.md to understand the business context, then generate professional LinkedIn posts. Use when user says "create LinkedIn post", "draft LinkedIn post about X", or when generating social media content.
---

# Create LinkedIn Post Skill

This skill creates professional LinkedIn post content aligned with your business goals and company handbook guidelines.

**Working directory:** `/mnt/d/Q4 - Updated/Hackathons/Hackathon 0/Bronze/AI_Employee_Vault`

## When to use

- When user asks to "create LinkedIn post" or "draft LinkedIn post"
- When user specifies a topic to post about on LinkedIn
- When generating social media content as part of marketing
- When creating business update posts

## Steps to follow

### 1. Read business context
Read the following files to understand the business:

**Business_Goals.md** (if exists):
- Revenue targets
- Key metrics
- Active projects
- Value proposition

**Company_Handbook.md**:
- Brand voice and tone
- Posting guidelines
- What topics are appropriate
- What should NOT be posted

### 2. Determine post topic
If user specified a topic:
- Use that as the primary theme
- Align with business goals if possible

If user didn't specify:
- Generate a post based on:
  - Recent completed tasks (from Done/)
  - Current active projects (from Business_Goals.md)
  - Industry trends or thought leadership
  - Company achievements

### 3. Determine post type
Choose appropriate LinkedIn post format:

**Professional Update:**
- Project milestones
- Achievements
- Company news

**Thought Leadership:**
- Industry insights
- Tips or advice
- Opinions on trends

**Engagement:**
- Questions to audience
- Discussions
- Polls

**Promotional (use sparingly):**
- Service announcements
- Case studies
- Testimonials

### 4. Generate post content
Create engaging LinkedIn post with:

**Structure:**
```markdown
[Hook - first line, grab attention]

[Main content - 2-4 paragraphs, valuable insights]

[Call to action or question]

[Hashtags: #relevant #tags]
```

**Guidelines:**
- 1,300-3,000 characters maximum
- Professional but conversational tone
- Include value for the reader
- End with question or CTA for engagement
- Use 3-5 relevant hashtags
- Avoid excessive self-promotion

**Voice/Style (from Company_Handbook):**
- Professional yet approachable
- No slang or overly casual language
- Industry-appropriate terminology
- Authentic voice

### 5. Create the post file
Save to `Needs_Action/LINKEDIN_POST_<timestamp>_<topic>.md`:

```markdown
---
type: linkedin_post
source: ai_employee
created: <ISO-8601 timestamp>
status: needs_approval
priority: medium
---

# LinkedIn Post Draft

## Topic
[Topic or theme]

## Post Type
[Professional Update/Thought Leadership/Engagement/Promotional]

## Content
[The actual LinkedIn post content]

## Hashtags
[#tag1 #tag2 #tag3]

## Target Audience
[Who this post is for]

## Notes
[Any additional context for approval]
```

### 6. Trigger approval workflow
- The file format includes `type: linkedin_post`
- `post-linkedin` skill or `linkedin_watcher.py` will detect this
- Approval workflow will be triggered automatically
- Post will not be sent until moved to `Approved/`

### 7. Log the draft
Append to `Logs/linkedin_drafts.json`:
```json
{
  "LINKEDIN_POST_<timestamp>_<topic>.md": {
    "timestamp": "<ISO-8601 timestamp>",
    "topic": "[topic]",
    "type": "[post_type]",
    "status": "draft_created",
    "awaiting_approval": true
  }
}
```

## Post types and templates

### Professional Update Template
```
Excited to announce that we've just completed [milestone]!

This [project/initiative] has been [months] in the making. We focused on:
• [Key achievement 1]
• [Key achievement 2]
• [Key achievement 3]

Thank you to everyone involved in making this happen.

#Achievement #ProjectUpdate #[CompanyName]
```

### Thought Leadership Template
```
In my experience working with [topic/industry], I've found that [insight].

Here's what I've learned:

1. [Lesson 1]
2. [Lesson 2]
3. [Lesson 3]

Would love to hear your thoughts or experiences with this.

#ThoughtLeadership #Insights #Learning
```

### Engagement Template
```
Quick question for my network:

When it comes to [topic/challenge], do you prefer:
• Option A: [description]
• Option B: [description]

Share your experience in the comments!

#Discussion #[Topic]
```

### Promotional Template (Use Sparingly)
```
Proud to share our latest work with [Client/Project Name]!

[Client]'s challenge: [Problem]
Our solution: [How you helped]
Result: [Outcome/impact]

Learn more: [Link to case study or website]

#CaseStudy #Success #ClientWork #[CompanyName]
```

## Important rules

**DO:**
- Read Business_Goals.md and Company_Handbook.md for context
- Create engaging, valuable content (not just promotional)
- Use appropriate post type for the topic
- Include relevant hashtags (3-5 max)
- Keep within LinkedIn character limits (3,000)
- Maintain professional tone from handbook
- Generate posts that provide value to readers
- Save with `type: linkedin_post` for approval workflow
- Log all drafts

**DO NOT:**
- Create purely promotional posts (mix with valuable content)
- Use slang or inappropriate language
- Exceed character limits
- Post without human approval (files go to Needs_Action first)
- Create posts that violate handbook guidelines
- Use excessive hashtags (more than 5)
- Copy competitors' content directly

## Error handling

If Business_Goals.md or Company_Handbook.md don't exist:
- Use default professional business tone
- Note that context files were missing
- Proceed with generic professional post

If topic is unclear:
- Ask user to clarify what they want to post about
- Do not guess the topic

## Example invocation

```
User: Create a LinkedIn post about our new AI automation service

Claude: [Reads Business_Goals.md and Company_Handbook.md]
       [Determines post type: Professional Update]
       [Generates engaging post about AI automation value]
       [Saves to Needs_Action/LINKEDIN_POST_20260327_ai_automation.md]
       [Logs draft creation]
       → Post draft created, awaiting your approval in Pending_Approval/
```

## Notes

- This skill supports Silver Tier requirement #3: "Automatically Post on LinkedIn"
- Posts require human approval before publishing
- Content is aligned with business goals and handbook guidelines
- Drafts are saved to Needs_Action/ for approval workflow
- LinkedIn character limit: 3,000 characters (recommended: 1,300-2,000)
- Hashtag best practice: 3-5 relevant tags
- Engagement-focused content performs better than purely promotional
