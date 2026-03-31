# AI Employee Skills Evaluation Report

**Date:** 2026-03-27
**Reference:** Building Autonomous FTEs in 2026.md
**Current Mode:** Silver (as per Company_Handbook.md)

---

## Executive Summary

This report evaluates all existing skills against the requirements specified in "Building Autonomous FTEs in 2026.md" for Bronze, Silver, and Gold tiers.

**Critical Finding:** Multiple skills have significant flaws that prevent proper tier progression and compliance with FTE requirements.

---

## Skills Overview

| Skill | Status | Tier Target | Critical Issues |
|--------|---------|---------------|-----------------|
| process-vault | Active | Bronze | Hard-coded path, missing skills, incomplete workflow |
| classifier | Active | Bronze | Missing categories, no email/LinkedIn specific handling |
| approval-writer | Active | Silver | Missing tiered permissions, no DEV_MODE, format issues |
| dashboard-updater | Active | Silver | Wrong format, missing CEO Briefing support |
| logger | Active | Bronze | Wrong format (MD instead of JSON), missing retention |
| email-reader | DEPRECATED | Silver | No replacement skill exists |
| email-drafter | DEPRECATED | Silver | No replacement skill exists |
| linkedin-post-drafter | DEPRECATED | Silver | No replacement skill exists |
| planner | Active | Silver | Missing Ralph Wiggum loop, no iteration tracking |

---

## Detailed Findings by Skill

### 1. process-vault (CRITICAL FLAWS)

**Current Purpose:** Bronze Tier vault processing

**Issues Identified:**

1. **Hard-coded directory path** - Violates portability requirements
   - Line 10: `Working directory: /mnt/d/Q4 - Updated/Hackathons/Hackathon 0/Bronze/AI_Employee_Vault`
   - Should use environment variable or relative path

2. **References non-existent skills**
   - Lines 24-26: References Explainer, Summarizer, Formatter skills that don't exist
   - These skills should be internal capabilities, not separate skills

3. **Does NOT integrate with classifier**
   - Line 19: Says "Determine task type" but doesn't use classifier skill
   - Should call classifier first, then route based on result

4. **Missing skill routing for email/LinkedIn**
   - No handling for Gmail or LinkedIn source types
   - Silver tier requires these integrations

5. **Explicitly disables Silver/Gold features**
   - Lines 65-69: Lists Silver/Gold features as "DO NOT"
   - Should enable tier progression, not disable features

**FTE Document Violations:**
- Section 3: Bronze Tier requires "All AI functionality as Agent Skills" - this skill creates new dependencies on non-existent skills
- Section 2C: MCP integration requires proper source handling (Gmail, LinkedIn, etc.)

---

### 2. classifier (CRITICAL FLAWS)

**Current Purpose:** Classify tasks as SIMPLE, COMPLEX, or SENSITIVE

**Issues Identified:**

1. **Missing task type categories**
   - No category for "scheduled tasks" (daily briefings, health checks)
   - No category for "approval execution" (files moved to Approved/)
   - No category for "plan execution" (following up on Plan files)

2. **No source-specific handling**
   - Treats all tasks identically regardless of source (gmail, linkedin, filesystem, scheduler)
   - Silver tier requires Gmail and LinkedIn integration with specific handling

3. **Missing classification for Gold tier**
   - No category for accounting/financial tasks
   - No category for social media posting across multiple platforms

4. **No DEV_MODE consideration**
   - Security requirements (Section 6.2) mandate DEV_MODE flag
   - Classifier should adjust behavior based on this flag

**FTE Document Violations:**
- Section 2C: MCP integration requires source-aware classification
- Section 6.2: Security requires DEV_MODE support

---

### 3. approval-writer (CRITICAL FLAWS)

**Current Purpose:** Create approval requests for SENSITIVE tasks

**Issues Identified:**

1. **No tiered permission thresholds**
   - Section 6.4 requires: "Email replies To known contacts New contacts, bulk sends"
   - Section 6.4 requires: "Payments < $50 recurring All new payees, > $100"
   - Current skill treats all as "high" risk with same workflow

2. **Missing DEV_MODE support**
   - Section 6.2: "Create a DEV_MODE flag that prevents any real external actions"
   - In DEV_MODE, should auto-approve low-risk actions for testing
   - Should log "would send" instead of actually sending

3. **Missing dry-run flag**
   - Section 6.2: "All action scripts should support a --dry-run flag"
   - Approval requests should include dry-run mode indicator

4. **Incomplete risk assessment**
   - Line 36: Always sets `risk_level: high`
   - Should calculate risk based on action type, amount, recipient familiarity

5. **No timeout/expires handling**
   - Approval files should expire after specified time
   - Section 6.4: Human accountability requires regular oversight

**FTE Document Violations:**
- Section 6.2: Missing DEV_MODE and --dry-run support
- Section 6.4: Missing tiered permission boundaries
- Section 6.3: No proper audit logging integration

---

### 4. dashboard-updater (CRITICAL FLAWS)

**Current Purpose:** Update Dashboard.md after processing tasks

**Issues Identified:**

1. **Wrong metrics tracked**
   - Section 4 "Business Handover" requires CEO Briefing support
   - Current template lacks CEO Briefing section
   - No revenue tracking, bottleneck tracking, or proactive suggestions

2. **Missing Business_Handbook integration**
   - Should read Company_Handbook.md for business goals and metrics
   - Should alert based on handbook thresholds

3. **No Monday Morning CEO Briefing**
   - Section 4: "The Standout Idea: Monday Morning CEO Briefing"
   - Dashboard should include briefings or link to them
   - No support for Business_Goals.md tracking

4. **Incorrect system version**
   - Line 38: `system_version: 0.1-silver`
   - Company_Handbook.md says "Active Mode: Silver"
   - Should detect mode from Company_Handbook, not hard-code

5. **Missing weekly stats calculation**
   - Should track tasks completed this week, month
   - Should track approval response times
   - Should track plan-to-execution ratio

**FTE Document Violations:**
- Section 4: Missing Monday Morning CEO Briefing integration
- Section 4: Missing Business_Goals.md tracking
- Section 4: No revenue/bottleneck tracking

---

### 5. logger (CRITICAL FLAWS)

**Current Purpose:** Log activities to activity.md

**Issues Identified:**

1. **Wrong format - Markdown instead of JSON**
   - Section 6.3 explicitly requires JSON format:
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
   - Current skill uses Markdown: `[2026-03-27 14:32] COMPLETED | ...`

2. **No retention policy**
   - Section 6.3: "Store logs in /Vault/Logs/YYYY-MM-DD.json and retain for a minimum 90 days"
   - Current skill writes to single activity.md file
   - Should create daily JSON files and rotate old ones

3. **Missing required audit fields**
   - Section 6.3 requires: timestamp, action_type, actor, target, parameters, approval_status, approved_by, result
   - Current skill only includes: timestamp, action label, file path, description

4. **No ISO timestamp format**
   - Line 27: Uses `[YYYY-MM-DD HH:MM]`
   - Should use ISO 8601 format: `YYYY-MM-DDTHH:MM:SSZ`

5. **Missing error logging**
   - Should log failures, retries, and recovery actions
   - Section 7: "Autonomous systems will fail. Plan for it."

**FTE Document Violations:**
- Section 6.3: Uses wrong format (MD instead of JSON)
- Section 6.3: Missing retention policy (90 days)
- Section 6.3: Missing required audit fields

---

### 6. planner (CRITICAL FLAWS)

**Current Purpose:** Create structured plans for complex tasks

**Issues Identified:**

1. **No Ralph Wiggum loop support**
   - Section 2D: "The Ralph Wiggum Loop" - keeps Claude iterating until complete
   - Current skill creates static plans
   - Should include loop configuration and completion promises

2. **No iteration tracking**
   - Plans should track iterations/attempts
   - Should support "max_iterations" parameter
   - Should generate completion promise tags

3. **No plan execution flow**
   - Creates plans but doesn't handle execution
   - Should integrate with process-vault for execution
   - Missing transition from Plan → Execution

4. **Missing Gold tier plan types**
   - No planning for accounting integration (Odoo)
   - No planning for social media cross-platform posting
   - No planning for CEO Briefing generation

5. **No dependency tracking**
   - Section 2D: "Claude sees its own previous failed output"
   - Plans should reference previous attempts
   - Should include rollback/recovery steps

**FTE Document Violations:**
- Section 2D: Missing Ralph Wiggum loop
- Section 2D: No iteration tracking or completion promises
- Section 4: No CEO Briefing planning support

---

### 7. email-reader (DEPRECATED - CRITICAL)

**Current Status:** Marked as "[DEPRECATED - Use silver-vault-processor for consistent workflow]"

**Issue:** NO REPLACEMENT SKILL EXISTS
- Silver tier requires Gmail integration
- No "silver-vault-processor" skill found
- Email handling is broken without this skill

**FTE Document Violations:**
- Section 3 (Silver Tier): "Two or more Watcher scripts (e.g., Gmail + Whatsapp + LinkedIn)"

---

### 8. email-drafter (DEPRECATED - CRITICAL)

**Current Status:** Marked as "[DEPRECATED - Use silver-vault-processor for consistent workflow]"

**Issue:** NO REPLACEMENT SKILL EXISTS
- Silver tier requires email reply capability
- No replacement for drafting email responses
- Email workflow is incomplete

**FTE Document Violations:**
- Section 3 (Silver Tier): Requires email integration with approval workflow

---

### 9. linkedin-post-drafter (DEPRECATED - CRITICAL)

**Current Status:** Marked as "[DEPRECATED - Use create-linkedin-post for consistent workflow]"

**Issue:** NO REPLACEMENT SKILL EXISTS
- Silver tier requires LinkedIn auto-posting
- No "create-linkedin-post" skill found
- LinkedIn workflow is incomplete

**FTE Document Violations:**
- Section 3 (Silver Tier): "Automatically Post on LinkedIn about business to generate sales"

---

## Missing Skills (Critical Gaps)

Based on FTE document requirements, these skills are completely missing:

### Required for Bronze Tier
1. **None** - Current skills theoretically cover Bronze (with fixes)

### Required for Silver Tier
1. **silver-vault-processor** - Unified task processing (referenced but doesn't exist)
2. **create-linkedin-post** - LinkedIn post creation and posting
3. **executor** - Executes approved tasks (referenced in CLAUDE.md but doesn't exist)

### Required for Gold Tier
1. **ceo-briefing-generator** - Monday Morning CEO Briefing
2. **accounting-integrator** - Odoo accounting integration
3. **multi-social-poster** - Facebook, Instagram, Twitter posting
4. **audit-generator** - Weekly business and accounting audit
5. **error-recovery** - Graceful degradation and recovery

---

## Architecture Issues

### Workflow Breakdown

**Current Flow:**
```
Inbox → Needs_Action → [Broken Skills] → Done
```

**Required Flow (Silver):**
```
Gmail Watcher → Needs_Action → classifier →
  ├─ SIMPLE → executor → Done
  ├─ COMPLEX → planner → Plans → executor → Done
  └─ SENSITIVE → approval-writer → Pending_Approval → (human) → Approved → executor → Done
```

### Integration Problems

1. **Skills don't call each other**
   - process-vault should call classifier first
   - Results should flow between skills
   - Current skills operate independently

2. **No skill chaining**
   - CLAUDE.md says "choose correct skill → execute"
   - But skills don't reference each other
   - Should have clear orchestration

3. **Missing executor skill**
   - CLAUDE.md line 64 references "executor skill"
   - No executor skill exists
   - Cannot execute approved tasks

---

## Security Violations

1. **No DEV_MODE implementation** (Section 6.2)
   - All skills should check DEV_MODE environment variable
   - In DEV_MODE: prevent real external actions, log "would do X"

2. **No --dry-run support** (Section 6.2)
   - All action skills should support dry-run flag
   - Should log intent without execution

3. **No credential protection** (Section 6.1)
   - No guidance on how to handle credentials
   - Should reference environment variables, not .env files in code

4. **No tiered permissions** (Section 6.4)
   - approval-writer treats all as "high" risk
   - Should have configurable thresholds for different actions

---

## Recommendations Priority

### Priority 1 (Critical - Blocks Silver Tier)
1. Create `executor` skill - Required for all task execution
2. Create `silver-vault-processor` skill - Replaces deprecated skills
3. Fix `logger` to use JSON format with 90-day retention
4. Fix `classifier` to handle all task types including approvals
5. Fix `process-vault` to integrate with classifier

### Priority 2 (High - Required for Silver Tier)
6. Create `create-linkedin-post` skill - Replace deprecated linkedin-post-drafter
7. Fix `approval-writer` with tiered permissions and DEV_MODE
8. Fix `dashboard-updater` with CEO Briefing support
9. Fix `planner` with Ralph Wiggum loop support

### Priority 3 (Medium - Security & Compliance)
10. Add DEV_MODE to all skills
11. Add --dry-run support to all action skills
12. Implement credential management guidance

### Priority 4 (Gold Tier - Future)
13. Create `ceo-briefing-generator` skill
14. Create `accounting-integrator` skill
15. Create `multi-social-poster` skill
16. Create `audit-generator` skill

---

## Conclusion

The current skill set has significant architectural flaws that prevent proper implementation of the FTE system:

**Critical Issues:**
- 3 skills are DEPRECATED with no replacements
- Logger uses wrong format (MD vs JSON)
- No executor skill for running tasks
- No integration between skills
- Missing security features (DEV_MODE, dry-run)

**Tier Compliance:**
- **Bronze Tier:** Partially functional with major fixes needed
- **Silver Tier:** NOT FUNCTIONAL - critical skills missing
- **Gold Tier:** NOT IMPLEMENTED - all Gold features missing

**Immediate Action Required:**
1. Create missing skills (executor, silver-vault-processor, create-linkedin-post)
2. Fix logger to use JSON format
3. Update classifier for complete task type handling
4. Integrate skills to work together as a pipeline

---

*Report generated by Claude Code Skill Creator*
