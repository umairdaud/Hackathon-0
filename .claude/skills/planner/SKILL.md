---
name: planner
description: Break down complex tasks into structured plans with clear objectives, steps, risks, and next actions. Includes completion promises, iteration tracking, and max_iterations support. Use for COMPLEX tasks that require careful sequencing, external dependencies, or business decisions before execution. Supports Ralph Wiggum Loop pattern for autonomous multi-step task completion.
---

# Skill: Planner

This skill creates structured plans for complex tasks following Silver Tier requirements with iteration support and completion promises.

**Working directory:** Uses `AI_EMPLOYEE_VAULT` environment variable or defaults to current working directory.

## When to Use
- When classifier returns Task Type: COMPLEX
- Task involves multiple steps or operations
- Task requires careful sequencing with dependencies between steps
- Task involves business decisions, external actions, or deployments
- Task needs human approval before execution
- User phrases like "plan this," "break this down," "how should I approach," or mentions of workflows, strategies, or roadmaps
- When using Ralph Wiggum Loop for autonomous completion

## Ralph Wiggum Loop Support

### Completion Promises

The planner can make **completion promises** that the loop uses to determine when to stop:

```markdown
## Completion Promise
<COMPLETION_TASK_COMPLETE>
```

Or promise-based:
```markdown
## Completion Promise
I will continue iterating until:
1. All plan steps are completed
2. Expected outcomes are achieved
3. All dependencies are resolved

When complete, I will output: <TASK_COMPLETE>
```

### Max Iterations

Plans can specify a maximum number of iterations:

```yaml
---
max_iterations: 10
iteration_count: 0
---

## Max Iterations: 10
**Current Iteration: 0**

This plan will execute up to 10 iterations to complete.
After each iteration, I will:
1. Check progress against steps
2. Update iteration_count
3. If not complete, continue
4. If max_iterations reached, return to user
```

### Iteration Tracking

Each plan includes tracking fields:

```yaml
---
iteration_count: 0
last_iteration_time: 2026-03-27T10:30:00Z
iteration_status: not_started
---
```

After each iteration:
```yaml
---
iteration_count: 1
last_iteration_time: 2026-03-27T10:45:00Z
iteration_status: in_progress
steps_completed:
  - step_1: "Completed at 10:45Z"
steps_pending:
  - step_2: "Pending"
  - step_3: "Pending"
---
```

## What to Do

### 1. Analyze Task
- Read the full task description and understand what's being requested
- Identify all operations, dependencies, and decisions needed
- Determine if task requires external systems, deployments, or human input
- Assess complexity and risk level
- Determine if Ralph Wiggum Loop is appropriate

### 2. Determine Loop Strategy

#### Strategy A: Simple Completion Promise
**Use for:** Straightforward tasks with clear completion criteria

```markdown
## Completion Strategy: Simple Promise

I will execute the steps below and output `<TASK_COMPLETE>` when all steps are finished.
```

#### Strategy B: Iterative with Max Iterations
**Use for:** Complex tasks that may require multiple attempts

```markdown
## Completion Strategy: Iterative

Max Iterations: 10
I will iterate through the steps, updating progress after each iteration.
If not complete after 10 iterations, I will return to user with status and next steps.
```

#### Strategy C: Promise-Based
**Use for:** Tasks with specific outcomes to achieve

```markdown
## Completion Strategy: Promise-Based

Completion Promise:
I will continue until all of the following are true:
- [ ] All files are created
- [ ] All tests pass
- [ ] Documentation is updated

When complete: <ALL_CHECKS_PASSED>
```

### 3. Define Objective
- State clearly what the plan aims to achieve
- Make it specific and actionable
- Include acceptance criteria or success conditions
- Define what "complete" means for the loop

### 4. Break Into Steps
- List each major action as a numbered step
- Include dependencies (what must complete before this step)
- Note which steps can run in parallel
- Mark steps that are iteration points (where loop can pause and resume)
- Include iteration checkpoints

### 5. Identify Risks
- List potential blockers or failure points
- Note decisions that could have significant impact
- Highlight dependencies that could create bottlenecks
- Consider rollback or recovery options
- Identify iteration failure modes

### 6. Define Completion Criteria
- Specific conditions that indicate task completion
- Measurable outcomes (files created, tests passing, etc.)
- Dependencies resolved status
- Expected final state

### 7. Suggest Next Action
- Recommend a clear, specific next step
- Make it actionable and executable
- Could be "Execute Step 1," "Create file X," or "Ask user for Y"
- Should move task forward meaningfully

### 8. Write Plan File

Create file: `Plans/PLAN_YYYYMMDD_HHMMSS.md`

```yaml
---
type: plan
action: complex_task_breakdown
created: <ISO timestamp>
original_task: <original_name>
status: ready_to_execute
max_iterations: <number or null>
iteration_count: 0
iteration_status: not_started
completion_strategy: <simple | iterative | promise_based>
---

# Plan: <Brief Title>

## Original Task
<paste the original user task here>

## Objective
<clear statement of what this plan achieves>

## Completion Promise
<what the Ralph Wiggum Loop will check for>
<COMPLETION_TASK_COMPLETE> or custom promise>

## Completion Strategy

<Strategy Name>: <description>

Max Iterations: <number if applicable>

**Current Iteration: 0**

<description of how iterations will work>

## Steps

1. **[First step]** <iteration checkpoint>
   - Dependency: None
   - Iteration: 1
   - Success criteria: <specific condition>

2. **[Second step]**
   - Dependency: Step 1 must complete
   - Iteration: 1
   - Success criteria: <specific condition>

3. **[Third step]** <iteration checkpoint>
   - Dependency: Step 2 must complete
   - Iteration: 2
   - Can run in parallel with: [Step 4]
   - Success criteria: <specific condition>

4. **[Fourth step]**
   - Dependency: Step 3 must complete
   - Iteration: 2
   - Success criteria: <specific condition>

## Iteration Checkpoints

| Iteration | Steps | Success Criteria | Status |
|-----------|-------|----------------|---------|
| 1 | Steps 1-2 | <criteria> | Pending |
| 2 | Steps 3-4 | <criteria> | Pending |
| 3 | Steps 5-6 | <criteria> | Pending |

## Risks

- [Risk 1 with potential impact and mitigation]
- [Iteration failure risk]: <how to handle>
- [Dependency risk]: <what to do if blocked>

## Completion Criteria

The task is complete when:
- [ ] <criterion 1>
- [ ] <criterion 2>
- [ ] <criterion 3>

## Next Action

<Specific, executable next step to move forward>
```

## Output Style

Use this exact structure for every plan:

1. **YAML Frontmatter** — metadata and iteration tracking
2. **Title** — brief, descriptive
3. **Original Task** — full user request
4. **Objective** — clear goal statement
5. **Completion Promise** — loop termination condition
6. **Completion Strategy** — how the loop will execute
7. **Steps** — numbered with dependencies and iterations
8. **Iteration Checkpoints** — table showing iteration breakdown
9. **Risks** — potential issues and mitigations
10. **Completion Criteria** — specific success conditions
11. **Next Action** — immediate next step

## Iteration Update Pattern

When a plan is executed in a loop, update the plan file with iteration progress:

```yaml
---
iteration_count: 1
last_iteration_time: 2026-03-27T10:45:00Z
iteration_status: in_progress
steps_completed:
  step_1: "Completed at 10:45Z"
  step_2: "Completed at 10:50Z"
steps_pending:
  step_3: "Pending"
  step_4: "Pending"
---

## Iteration 1 Progress

### Completed Steps
- ✅ Step 1: [First step description]
  - Completed at: 10:45Z
  - Result: [brief outcome]

- ✅ Step 2: [Second step description]
  - Completed at: 10:50Z
  - Result: [brief outcome]

### Current Step
- 🔄 Step 3: [Third step description]
  - Started at: 10:51Z
  - Status: In progress

### Remaining Steps
- ⏳ Step 4: [Fourth step description]
  - Blocked by: Step 3 completion

### Iteration Result
Status: In progress
Completion: 30%
```

## Ralph Wiggum Loop Integration

### Loop Entry
When loop starts with a plan:

1. Read plan file
2. Identify `completion_strategy`
3. Determine current iteration from `iteration_count`
4. Identify next steps to execute

### Loop Execution
For each iteration:

1. Execute pending steps for current iteration
2. Update plan file with progress
3. Check `completion_criteria`
4. If not met:
   - Increment `iteration_count`
   - Check against `max_iterations`
   - If under max, continue
   - If at max, return to user with status
5. If met:
   - Output `completion_promise` value
   - Mark plan as complete

### Loop Exit Conditions

The loop stops when:
1. All `completion_criteria` are met → Output completion promise
2. `max_iterations` reached → Return to user with status
3. Critical error occurs → Log error and return to user
4. User intervenes → Stop and wait for instruction

## Quality Rules

- Plans must be **concise but comprehensive**
- Steps must be **specific and executable**
- Completion criteria must be **measurable**
- Iteration checkpoints must be **clear**
- Risks must be **honest and include mitigations**
- Next action must be **immediately actionable**
- Use **clear, direct language** — avoid jargon where possible

## When to Use Ralph Wiggum Loop

### Good Candidates
- Multi-step file operations
- Task sequences with clear checkpoints
- Repetitive operations (e.g., processing multiple files)
- Tasks with retry requirements
- Multi-phase deployments

### Poor Candidates
- Single-step tasks (use SIMPLE path)
- Tasks requiring human judgment
- Tasks with unknown dependencies
- Creative/subjective tasks
- Tasks that complete quickly (< 30 seconds)

## Never

- Never create vague steps
- Never skip iteration tracking when using Ralph Wiggum Loop
- Never set max_iterations without considering task complexity
- Never create plans without completion criteria
- Never use Ralph Wiggum Loop for simple tasks
- Never set completion criteria that can't be objectively measured

## Integration Notes

**Works with:**
- classifier skill (identifies COMPLEX tasks)
- executor skill (executes plan steps)
- logger skill (logs plan creation and progress)
- Ralph Wiggum Loop (autonomous completion)

**Enables:**
- Autonomous multi-step task completion
- Iterative progress tracking
- Complex task breakdown
- Completion promise enforcement

## Reference

- Building Autonomous FTEs in 2026.md: Section 2D (Ralph Wiggum Loop)
- silver-vault-processor/SKILL.md: Workflow pattern
- executor/SKILL.md: Plan execution

## Example Plan with Ralph Wiggum Loop

```yaml
---
type: plan
action: process_multiple_files
created: 2026-03-27T10:30:00Z
original_task: FILE_batch_process.md
status: ready_to_execute
max_iterations: 10
iteration_count: 0
iteration_status: not_started
completion_strategy: iterative
---

# Plan: Batch Process Files

## Original Task
Process all markdown files in Needs_Action/, create summaries, and move to Done/.

## Objective
Process all pending files efficiently and create organized summaries.

## Completion Promise
<ALL_FILES_PROCESSED>

## Completion Strategy

**Strategy: Iterative with Max Iterations**

Max Iterations: 10
I will process files in batches, updating progress after each iteration.
If all files are processed before 10 iterations, I will output the completion promise early.

**Current Iteration: 0**

Process up to 5 files per iteration. Update plan with counts after each iteration.

## Steps

1. **List files in Needs_Action/** <iteration checkpoint>
   - Dependency: None
   - Iteration: 1
   - Success criteria: File list generated

2. **Process first batch of 5 files** <iteration checkpoint>
   - Dependency: Step 1
   - Iteration: 1
   - Success criteria: 5 files processed and summaries created

3. **Process second batch of 5 files** <iteration checkpoint>
   - Dependency: Step 2
   - Iteration: 2
   - Success criteria: Next 5 files processed

4. **Final cleanup and update** <iteration checkpoint>
   - Dependency: All processing steps
   - Iteration: 3
   - Success criteria: All files moved to Done/

## Iteration Checkpoints

| Iteration | Steps | Success Criteria | Files Remaining | Status |
|-----------|-------|----------------|----------------|---------|
| 1 | Steps 1-2 | 5 files processed | Pending count | Pending |
| 2 | Step 3 | 10 files processed | Pending count | Pending |
| 3 | Step 4 | All files done | 0 | Pending |

## Completion Criteria

The task is complete when:
- [ ] All files in Needs_Action/ are processed
- [ ] All summaries are created in Done/
- [ ] All original files are moved to Done/
- [ ] Dashboard is updated with final counts

## Next Action
Start iteration 1: List all files in Needs_Action/ and begin processing first batch.
```
