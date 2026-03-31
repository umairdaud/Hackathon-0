# Skill Fix Plan - AI Employee FTE Project

**Date:** 2026-03-27
**Reference:** Building Autonomous FTEs in 2026.md
**Goal:** Fix all skill flaws and enable proper Bronze → Silver → Gold progression

---

## Phase 1: Critical Fixes (Priority 1)

### Fix 1.1: Create Executor Skill
**Status:** MISSING - BLOCKING
**Skill Name:** `executor`
**Purpose:** Execute approved tasks and execute simple tasks directly

**Requirements:**
1. Handle task execution from Approved/ folder
2. Handle direct execution of SIMPLE tasks
3. Execute tasks via MCP where required
4. Move completed tasks to Done/ with RESULT_ prefix
5. Call logger after each execution

**Implementation Steps:**
1. Create `/mnt/d/Q4 - Updated/Hackathons/Hackathon 0/Bronze/.claude/skills/executor/`
2. Create `SKILL.md` with:
   - Name: executor
   - Description: Execute approved tasks and simple tasks via MCP where required
   - When to use: For files in Approved/ or SIMPLE classified tasks
   - Task execution logic
   - MCP integration pattern
   - Error handling and logging
3. Implement MCP call patterns for:
   - Email sending
   - LinkedIn posting
   - File operations
4. Add DEV_MODE check - in DEV_MODE, log "would execute" instead of executing
5. Add --dry-run support
6. Add comprehensive error handling

**Validation:**
- Test with mock approval file
- Test with SIMPLE task
- Verify proper logging

---

### Fix 1.2: Create Silver Vault Processor Skill
**Status:** MISSING - BLOCKING
**Skill Name:** `silver-vault-processor`
**Purpose:** Unified task processing for Silver tier (replaces deprecated skills)

**Requirements:**
1. Replace process-vault, email-reader, email-drafter, linkedin-post-drafter
2. Integrate with classifier skill first
3. Route to appropriate skill based on classification:
   - SIMPLE → executor (direct)
   - COMPLEX → planner → executor
   - SENSITIVE → approval-writer
4. Handle all source types: gmail, linkedin, filesystem, scheduler
5. Use relative path or env variable for vault location

**Implementation Steps:**
1. Create `/mnt/d/Q4 - Updated/Hackathons/Hackathon 0/Bronze/.claude/skills/silver-vault-processor/`
2. Create `SKILL.md` with:
   - Name: silver-vault-processor
   - Description: Process Silver tier vault tasks with full classification and routing
   - When to use: "process vault", "process tasks", or any batch processing request
   - Workflow: classifier → route → execute
   - Source handling (gmail, linkedin, filesystem, scheduler)
3. Remove hard-coded path, use `AI_EMPLOYEE_VAULT` env variable
4. Implement skill chaining logic:
   - Call classifier first
   - Read classifier output
   - Route based on Task Type
   - Call appropriate next skill
5. Add source-specific handling:
   - gmail: Parse email structure
   - linkedin: Extract post content
   - filesystem: Read file content
   - scheduler: Parse scheduled task type
6. Integrate with logger for all actions

**Validation:**
- Test with each source type
- Verify proper skill chaining
- Test tier progression (Bronze → Silver)

---

### Fix 1.3: Fix Logger to JSON Format
**Status:** CRITICAL - WRONG FORMAT
**Skill:** `logger`

**Required Changes:**

1. **Change format from Markdown to JSON**
   - Current: `[YYYY-MM-DD HH:MM] ACTION | file → output`
   - Required (Section 6.3):
     ```json
     {
       "timestamp": "2026-01-07T10:30:00Z",
       "action_type": "email_send",
       "actor": "claude_code",
       "target": "client@example.com",
       "parameters": {"subject": "Invoice #123"},
       "approval_status": "approved",
       "approved_by": "human",
       "result": "success"
     }
     ```

2. **Add 90-day retention policy**
   - Create daily files: `Logs/YYYY-MM-DD.json`
   - Delete files older than 90 days
   - Add rotation logic to skill

3. **Add all required audit fields** (Section 6.3):
   - timestamp (ISO 8601 format)
   - action_type
   - actor
   - target
   - parameters (JSON object)
   - approval_status
   - approved_by
   - result

4. **Add error logging**
   - Log failures with error details
   - Log retry attempts
   - Log recovery actions

**Implementation:**
1. Edit `/.claude/skills/logger/SKILL.md`
2. Update entry format section with JSON structure
3. Add retention policy section
4. Update examples with JSON format
5. Add error logging action label

**Validation:**
- Create test log entry
- Verify JSON structure
- Test file rotation

---

### Fix 1.4: Fix Classifier for All Task Types
**Status:** INCOMPLETE
**Skill:** `classifier`

**Required Changes:**

1. **Add missing task type: APPROVAL_EXECUTION**
   - For files moved to Approved/ folder
   - These are approved sensitive tasks ready for execution
   - Should route to executor

2. **Add missing task type: PLAN_EXECUTION**
   - For following up on Plan.md files
   - Execute step-by-step from plan
   - Should route to executor with plan context

3. **Add missing task type: SCHEDULED_TASK**
   - For daily briefings, health checks
   - For any scheduler-generated tasks
   - Should handle differently from user-initiated tasks

4. **Add source-aware classification**
   - Gmail source: Adjust for email-specific contexts
   - LinkedIn source: Adjust for social media contexts
   - Filesystem source: Standard handling
   - Scheduler source: Recognize scheduled tasks

5. **Add Gold tier categories** (for future):
   - ACCOUNTING_TASK: For Odoo integration
   - SOCIAL_MEDIA_TASK: For multi-platform posting
   - AUDIT_TASK: For weekly audits

6. **Add DEV_MODE consideration**
   - In DEV_MODE: All actions classified as lower risk
   - Allow auto-approval of test actions
   - Log mode in output

**Implementation:**
1. Edit `/.claude/skills/classifier/SKILL.md`
2. Add new task type sections
3. Add source-specific handling rules
4. Add DEV_MODE section
5. Update examples with new types
6. Update output format with all types

**Validation:**
- Test with each task type
- Test with each source type
- Verify proper routing

---

### Fix 1.5: Fix Process-Vault Integration
**Status:** BROKEN - NO INTEGRATION
**Skill:** `process-vault`

**Required Changes:**

1. **Remove hard-coded directory path**
   - Use `AI_EMPLOYEE_VAULT` environment variable
   - Or use relative path from skill location
   - Add fallback to current directory

2. **Integrate with classifier**
   - Call classifier skill first for each task
   - Read Task Type output
   - Route based on classification

3. **Remove references to non-existent skills**
   - Remove Explainer, Summarizer, Formatter references
   - Replace with inline capability descriptions
   - Or integrate as sub-functions within the skill

4. **Add source handling**
   - Process gmail source tasks properly
   - Process linkedin source tasks properly
   - Process scheduler source tasks properly

5. **Remove Silver/Gold feature blocks**
   - Change "DO NOT" lists to "Use appropriate workflow"
   - Enable tier progression
   - Document when each feature is used

**Implementation:**
1. Edit `/.claude/skills/process-vault/SKILL.md`
2. Remove hard-coded path
3. Add classifier call step
4. Update routing logic
5. Add source handling
6. Enable tier features

**Validation:**
- Test with each source type
- Verify classifier integration
- Test path flexibility

---

## Phase 2: High Priority Fixes (Priority 2)

### Fix 2.1: Create LinkedIn Post Skill
**Status:** MISSING
**Skill Name:** `create-linkedin-post`
**Purpose:** Create and post LinkedIn content with approval workflow

**Requirements:**
1. Replace deprecated linkedin-post-drafter
2. Support drafting (COMPLEX) and posting (SENSITIVE)
3. Create approval requests for posting
4. Execute via Playwright MCP after approval
5. Track posted content in Logs/linkedin_approved_posts.json

**Implementation:**
1. Create skill directory
2. Implement draft scenario (create plan)
3. Implement post scenario (create approval)
4. Add Playwright MCP integration
5. Add DEV_MODE and --dry-run
6. Integrate with logger

---

### Fix 2.2: Fix Approval Writer with Tiered Permissions
**Status:** NEEDS ENHANCEMENT
**Skill:** `approval-writer`

**Required Changes:**

1. **Implement tiered permission thresholds** (Section 6.4)
   - Email replies:
     - To known contacts: Auto-approve (if amount < $50)
     - New contacts: Require approval
     - Bulk sends: Require approval
   - Payments:
     - < $50 recurring: Auto-approve
     - All new payees: Require approval
     - > $100: Require approval
   - Social media:
     - Scheduled posts: Auto-approve
     - Replies/DMs: Require approval
   - File operations:
     - Create/read: Auto-approve
     - Delete/move outside vault: Require approval

2. **Add DEV_MODE support**
   - In DEV_MODE: Log approval request but allow auto-approve for testing
   - Flag approval file as "dev_mode: true"

3. **Add --dry-run support**
   - If dry-run: Create approval file with "dry_run: true"
   - Log "would approve" instead of actual approval

4. **Dynamic risk assessment**
   - Calculate risk_level based on:
     - Action type
     - Amount (for payments)
     - Recipient familiarity
     - New vs recurring action
   - Output: low, medium, high

5. **Add timeout handling**
   - Set expires field to 24 hours from creation
   - Document timeout in approval file
   - Alert on stale approvals

**Implementation:**
1. Edit approval-writer/SKILL.md
2. Add tiered permission logic section
3. Add DEV_MODE section
4. Add dry-run handling
5. Update risk assessment rules
6. Add timeout/expires field

---

### Fix 2.3: Fix Dashboard Updater with CEO Briefing
**Status:** INCOMPLETE
**Skill:** `dashboard-updater`

**Required Changes:**

1. **Read Company_Handbook.md for business goals**
   - Extract revenue targets
   - Extract metrics and thresholds
   - Extract active projects

2. **Add CEO Briefing section**
   - Link to Briefings/ folder
   - Show latest briefing date
   - Alert if briefing is stale (>7 days)

3. **Track business metrics** (Section 4)
   - Revenue: Track from Done/ tasks
   - Bottlenecks: Identify tasks taking too long
   - Subscription costs: Track from Logs/

4. **Dynamic system version**
   - Read mode from Company_Handbook.md
   - Update dashboard accordingly
   - Don't hard-code version

5. **Weekly stats calculation**
   - Tasks completed this week
   - Approval response times
   - Plan-to-execution ratio

**Implementation:**
1. Edit dashboard-updater/SKILL.md
2. Add Business_Handbook reading step
3. Add CEO Briefing section
4. Add metrics tracking
5. Add weekly stats calculation
6. Update template with new sections

---

### Fix 2.4: Fix Planner with Ralph Wiggum Loop
**Status:** INCOMPLETE
**Skill:** `planner`

**Required Changes:**

1. **Add Ralph Wiggum loop support** (Section 2D)
   - Include completion promise in plan
   - Support "max_iterations" parameter
   - Include iteration tracking

2. **Add iteration tracking**
   - Track current iteration number
   - Log previous attempts
   - Include recovery steps

3. **Add plan execution flow**
   - Document transition from Plan → Execution
   - Include step-by-step execution guide
   - Reference executor skill

4. **Add Gold tier plan types** (for future)
   - Accounting integration plans
   - Social media cross-platform plans
   - CEO Briefing generation plans

5. **Add dependency tracking**
   - Document step dependencies
   - Support parallel operations
   - Include rollback steps

**Implementation:**
1. Edit planner/SKILL.md
2. Add Ralph Wiggum section
3. Add iteration tracking
4. Add execution flow
5. Add Gold tier types (as TODOs)
6. Update examples

---

## Phase 3: Security & Compliance (Priority 3)

### Fix 3.1: Add DEV_MODE to All Skills
**Skills to update:**
- classifier
- approval-writer
- executor (new)
- silver-vault-processor (new)
- create-linkedin-post (new)
- planner

**Implementation:**
1. Add DEV_MODE check to each skill
2. In DEV_MODE:
   - Prevent real external actions
   - Log "would do X" instead
   - Allow auto-approval of low-risk actions
   - Flag all outputs with dev_mode: true

---

### Fix 3.2: Add --dry-run to All Action Skills
**Skills to update:**
- executor (new)
- silver-vault-processor (new)
- create-linkedin-post (new)
- approval-writer

**Implementation:**
1. Add dry-run parameter support
2. In --dry-run:
   - Create approval/result files with dry_run: true
   - Log intended actions without execution
   - Return success without external calls

---

### Fix 3.3: Implement Credential Management Guidance
**Implementation:**
1. Add credentials section to all action skills
2. Reference environment variables:
   - `GMAIL_API_KEY`
   - `LINKEDIN_SESSION`
   - `BANK_API_TOKEN`
3. Reference secrets managers:
   - macOS Keychain
   - Windows Credential Manager
   - 1Password CLI
4. Add rotation reminders to logs

---

## Phase 4: Gold Tier Skills (Priority 4 - Future)

### Gold Skills to Create:
1. **ceo-briefing-generator** - Monday Morning CEO Briefing
2. **accounting-integrator** - Odoo accounting integration
3. **multi-social-poster** - Facebook, Instagram, Twitter posting
4. **audit-generator** - Weekly business and accounting audit
5. **error-recovery** - Graceful degradation and recovery

---

## Implementation Order

### Week 1: Critical Fixes (Phase 1)
1. Create executor skill (Day 1)
2. Create silver-vault-processor skill (Day 2-3)
3. Fix logger skill (Day 4)
4. Fix classifier skill (Day 5)

### Week 2: Integration (Phase 1 completion)
5. Fix process-vault skill (Day 1)
6. Integration testing (Day 2-3)
7. Silver tier validation (Day 4-5)

### Week 3: High Priority (Phase 2)
8. Create create-linkedin-post skill (Day 1-2)
9. Fix approval-writer skill (Day 3-4)
10. Fix dashboard-updater skill (Day 5)

### Week 4: Enhanced Features (Phase 2-3)
11. Fix planner skill (Day 1-2)
12. Add DEV_MODE to all skills (Day 3-4)
13. Security validation (Day 5)

---

## Validation Criteria

### Bronze Tier Validation
- [ ] Skills integrate properly
- [ ] process-vault works with all sources
- [ ] logger uses JSON format
- [ ] Basic tasks complete end-to-end

### Silver Tier Validation
- [ ] Classifier handles all task types
- [ ] Approval workflow works end-to-end
- [ ] Executor handles approved tasks
- [ ] LinkedIn posting works with approval
- [ ] Email workflow works end-to-end
- [ ] Dashboard shows CEO Briefing info
- [ ] All skills have DEV_MODE

### Security Validation
- [ ] DEV_MODE prevents external actions
- [ ] --dry-run works for all action skills
- [ ] Logger uses correct JSON format
- [ ] Credentials are properly managed
- [ ] Tiered permissions work correctly

---

*Plan created for AI Employee FTE Project*
