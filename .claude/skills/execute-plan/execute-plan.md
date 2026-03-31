---
name: execute-plan
description: Execute plans step-by-step from Plans/ folder. Read a PLAN_*.md file, execute the Next Action step, mark progress, and continue until the plan is complete. Use when user says "execute plan", "continue plan", or when processing a plan from Plans/ folder.
---

# Execute Plan Skill

This skill executes plans created by the planner skill. It works through plans step-by-step, marking progress until completion.

**Working directory:** `/mnt/d/Q4 - Updated/Hackathons/Hackathon 0/Bronze/AI_Employee_Vault`

## When to use

- When a plan exists in `Plans/` folder that needs execution
- When user says "execute plan" or "continue plan"
- When user specifies a plan file to execute
- When processing COMPLEX tasks that have been planned

## Steps to follow

### 1. Locate the plan
- Use `Glob` to find files in `Plans/` matching pattern: `PLAN_*.md`
- If user specified a plan name, use that specific file
- Otherwise, find the most recent plan not yet executed

### 2. Read the plan
- Read the full content of the plan file
- Extract:
  - Original task
  - Objective
  - All numbered steps
  - Risks
  - Current "Next Action"

### 3. Check plan status
Look for progress markers in the plan:
- If steps have `- [x]` markers, the plan is in progress
- If all steps are marked `- [x]`, the plan is complete
- If steps have `- [ ]` markers, the plan needs execution

### 4. Execute the "Next Action"
The plan should have a "Next Action" section at the end. This is what to execute now.

**If "Next Action" is clear:**
1. Execute the next action
2. Use appropriate skills if needed (explainer, summarizer, formatter, etc.)
3. Capture results

**If "Next Action" is a step number (e.g., "Execute Step 3"):**
1. Find Step 3 in the plan
2. Execute that step
3. Mark Step 3 as complete: `- [x]`
4. Determine what the new "Next Action" should be

### 5. Mark progress in the plan
Update the plan file to show progress:

**Mark completed step as done:**
```markdown
- [x] 1. First step (completed at 2026-03-27 10:30)
```

**Update the "Next Action" section:**
```markdown
## Next Action
Execute Step 2: [Description of step 2]
```

### 6. Execute steps sequentially
Continue the execution loop:
1. Execute current "Next Action"
2. Mark step as complete with timestamp
3. Update "Next Action" to the following step
4. Repeat until all steps are complete

### 7. Handle dependencies
If a step has dependencies noted:
```markdown
- Dependency: [what must complete first]
```

**Verify:** The dependency step must be marked `- [x]` before proceeding
**If not complete:** Execute the dependency step first
**Then:** Continue with the original step

### 8. Handle parallel steps
If a step notes parallel execution:
```markdown
- Can run in parallel with: [other step]
```

**Option A:** Execute the main step (recommended)
**Option B:** Mark the parallel step as in progress too

### 9. Check for completion
When all steps are marked `- [x]`:

1. Verify objective was achieved
2. Review "Risks" section - were any realized?
3. Create result file in `Done/RESULT_<original_plan_name>.md`:
   ```markdown
   ---
   type: plan_result
   original_plan: <plan_filename>
   completed_at: <ISO-8601 timestamp>
   status: complete
   ---

   # Plan Execution Complete

   Plan executed successfully.

   ## Steps Completed
   - [x] Step 1
   - [x] Step 2
   - [x] Step 3

   ## Outcome
   [What was achieved]

   ## Notes
   [Any issues encountered or lessons learned]
   ```

4. Move the plan file from `Plans/` to `Done/`

### 10. Handle blockers
If a step cannot be executed due to a blocker:

1. Identify the blocker clearly
2. Create a new plan file: `Plans/BLOCKED_<timestamp>_<original_plan_name>.md` with:
   - Original plan reference
   - Which step is blocked
   - What the blocker is
   - Proposed solution
3. Update the original plan with a note:
   ```markdown
   **BLOCKED:** Blocked on [blocker] - See BLOCKED_*.md
   ```
4. Inform user about the blockage

### 11. Handle risks that occurred
If a risk from the plan is realized:

1. Document the risk occurrence in the plan
2. Note what happened and impact
3. Update the plan if mitigation is needed
4. Continue with alternative steps if available

## Important rules

**DO:**
- Execute plans step-by-step, not all at once
- Mark each step with timestamp when complete
- Update "Next Action" after each step
- Honor dependencies between steps
- Handle blockers by creating new plans
- Verify all steps are complete before finishing
- Create result file in `Done/`
- Move completed plans to `Done/`

**DO NOT:**
- Execute all steps at once (must be sequential)
- Skip steps marked with dependencies
- Ignore "Next Action" section
- Mark steps complete without actually executing
- Delete the plan file without creating result
- Execute blocked steps without resolving the blocker

## Plan update format

When marking a step complete:
```markdown
- [x] 1. First step (completed: 2026-03-27 10:30:00 UTC, duration: 5m)
```

When updating Next Action:
```markdown
## Next Action
Execute Step 2: Description of step 2

**Expected duration:** 10 minutes
**Start time:** When Step 2 is executed
```

## Error handling

If execution fails on a step:
1. Document the error in the plan
2. Mark the step with error status:
   ```markdown
   - [ERROR] 3. Step that failed (failed: 2026-03-27 10:35:00 UTC)
   **Error:** [error message]
   **Retry:** Yes/No
   ```
3. If retryable, mark step for retry and continue
4. If not retryable, create BLOCKED plan and stop execution

## Example invocation

```
User: Execute the plan in Plans/PLAN_20260327_103000.md

Claude: [Reads plan]
       [Executes Step 1: Create project structure]
       [Marks Step 1 as complete]
       [Updates Next Action to Step 2]
       [Executes Step 2: Set up dependencies]
       [Continues until all steps complete]
       → Plan executed successfully, moved to Done/
```

## Notes

- This skill completes the COMPLEX task workflow
- Plans are created by planner skill
- This skill executes them systematically
- Progress tracking is built into the plan file
- Blockers and risks are handled with new sub-plans
- All execution is logged for audit trail
