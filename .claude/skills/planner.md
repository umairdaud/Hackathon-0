---
name: planner
description: Create a structured plan for COMPLEX tasks. Use when a task requires multiple steps, research, or decisions before execution. Never execute the task — only plan it.
---

# Skill: Planner

## When to Use
When classifier returns Task Type: COMPLEX.

## What to Do

1. Read the full task content from the FILE_* file
2. Understand the objective
3. Break it into clear, ordered steps
4. Identify risks or unknowns
5. Write a PLAN_ file to Plans/

## Never
- Never execute the task
- Never make assumptions about missing information
- Never create plans for SENSITIVE tasks (those go to approval)

## Output Format

Create file: `Plans/PLAN_YYYYMMDD_HHMMSS.md`

```
---
type: plan
created: <ISO timestamp>
original_task: <original_name from FILE_* frontmatter>
status: pending
---

# Plan: <short task title>

## Original Task
<paste the full task content here exactly as written>

## Objective
<one clear sentence: what needs to be accomplished>

## Steps
- [ ] Step 1: <specific action>
- [ ] Step 2: <specific action>
- [ ] Step 3: <specific action>

## Risks
<what could go wrong or what information is missing>

## Next Action
<what the human should do next — review, provide info, or approve execution>
```

## Reference
Follow the structure shown in Plans/sample_plan.md if it exists.

## Quality Rules
- Steps must be specific and actionable, not vague
- Each step should be completable independently
- Risks must be honest — do not hide unknowns
- Next Action must be clear so the human knows what to do
