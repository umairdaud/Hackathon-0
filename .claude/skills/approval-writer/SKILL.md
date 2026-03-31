---
name: approval-writer
description: Create approval requests with tiered permissions for SENSITIVE tasks. Use when tasks require external action, sending messages, posting content, or irreversible operations. Implements Bronze/Silver/Gold tier thresholds, dynamic risk assessment, DEV_MODE support, and JSON audit logging. Never execute action — only write approval request.
---

# Skill: Approval Writer

This skill creates approval requests following Silver Tier requirements with tiered permissions, dynamic risk assessment, and full audit logging.

**Working directory:** Uses `AI_EMPLOYEE_VAULT` environment variable or defaults to current working directory.

## When to Use
- When classifier returns Task Type: SENSITIVE
- When task involves:
  - External actions (sending emails, posting to social media)
  - Irreversible operations (file deletion, database changes)
  - Financial actions (payments, transfers)
  - Messages or communications to external parties

## Tiered Permission Thresholds

### Bronze Tier (Low Risk)
Actions that can be auto-approved or require minimal review:

| Action Category | Threshold | Auto-Approve? |
|----------------|-----------|-----------------|
| Email replies to known contacts | < $50 impact | Yes |
| Drafting content (email, post) | No impact | Yes |
| File reads within vault | No impact | Yes |
| Scheduled posts (pre-reviewed) | < 100 chars | Yes |

### Silver Tier (Medium Risk)
Actions requiring standard human approval:

| Action Category | Threshold | Approval Required |
|----------------|-----------|-------------------|
| Email replies to new contacts | Any | Yes |
| Email sends to multiple recipients | > 1 recipient | Yes |
| Social media posts | Any | Yes |
| File operations (move, copy) | Any | Yes |
| Payments under threshold | < $100 | Yes |

### Gold Tier (High Risk)
Actions always requiring strict approval:

| Action Category | Threshold | Approval Required |
|----------------|-----------|-------------------|
| Payments to new payees | Any | Yes |
| Payments over threshold | > $100 | Yes |
| Financial data access | Any | Yes |
| Account configuration changes | Any | Yes |
| Bulk operations | > 10 items | Yes |
| System configuration | Any | Yes |

## DEV_MODE Behavior

When `DEV_MODE` environment variable is set to `true`:

- Skip all approval requirements
- Log all actions as "dev_mode_override"
- Include DEV_MODE flag in all approval files
- Allow execution of normally sensitive actions
- Still create approval files for audit trail

Example DEV_MODE approval:
```yaml
---
dev_mode: true
skip_approval: true
reason: Development mode active
---
```

## Dynamic Risk Assessment

Calculate risk level based on these factors:

### Risk Factors
1. **Financial Impact** (0-4 points)
   - No financial impact: 0
   - < $10: 1
   - $10-$50: 2
   - $50-$100: 3
   - > $100: 4

2. **Reversibility** (0-3 points)
   - Fully reversible: 0
   - Reversible with effort: 1
   - Reversible with difficulty: 2
   - Irreversible: 3

3. **Audience Size** (0-3 points)
   - Single person: 0
   - Small group (2-5): 1
   - Medium group (6-50): 2
   - Public/Large (>50): 3

4. **External Reach** (0-2 points)
   - Internal only: 0
   - Known external: 1
   - Unknown/public: 2

### Risk Level Calculation
```python
total_risk = financial + reversibility + audience + external

if total_risk <= 2:
    risk_level = "low"
elif total_risk <= 5:
    risk_level = "medium"
else:
    risk_level = "high"
```

### Tier Recommendations
- **Low risk** → Bronze tier (may auto-approve based on rules)
- **Medium risk** → Silver tier (standard approval required)
- **High risk** → Gold tier (strict approval required)

## What to Do

### 1. Read Full Task
- Read entire task content from FILE_* file
- Extract frontmatter (type, source, etc.)
- Understand exactly what action is requested

### 2. Assess Risk
- Calculate risk score using factors above
- Determine risk level (low/medium/high)
- Identify tier threshold applicable
- Check DEV_MODE status

### 3. Write Approval File
Create file: `Pending_Approval/APPROVAL_YYYYMMDD_HHMMSS.md`

```yaml
---
type: approval_request
action: <exact action type: linkedin_post | email_send | email_reply | file_delete | payment | configuration_change>
source: <original_name from FILE_* frontmatter>
created: <ISO timestamp>
risk_level: low | medium | high
risk_score: <calculated score 0-12>
tier_required: bronze | silver | gold
dev_mode: <true if active, false otherwise>
status: pending
expires: <ISO timestamp 24 hours from creation>
---

# Approval Required

## Task Summary
<one paragraph: what the task is asking for>

## Risk Assessment

### Risk Factors
- **Financial Impact**: <score> - <description>
- **Reversibility**: <score> - <description>
- **Audience Size**: <score> - <description>
- **External Reach**: <score> - <description>

**Total Risk Score**: <total> / 12
**Risk Level**: <low/medium/high>
**Tier Required**: <bronze/silver/gold>

<explain why this requires human approval — what could go wrong if executed incorrectly>

## Proposed Action

<exactly what will happen if approved — be specific and include all parameters>

## Content to be Used

<paste the exact content that will be sent, posted, or used — emails, post text, etc.>

## Expected Outcome

<what the result will look like after successful execution>

## Approval Requirements

Based on <tier_required> tier:

- [ ] Review proposed action carefully
- [ ] Verify content accuracy
- [ ] Confirm recipient/target is correct
- [ ] Check financial impact if applicable
- [ ] Approve or reject within 24 hours

## To Approve

Move this file to: Approved/

## To Reject
Move this file to: Rejected/

## DEV_MODE Override
**ACTIVE**: This approval is in development mode and may bypass normal approval requirements.
All actions are logged for audit purposes.
```

### 4. Log to Logger

Call **logger** skill with JSON audit entry:

```json
{
  "timestamp": "2026-03-27T10:30:00Z",
  "action_type": "approval_request",
  "actor": "claude_code",
  "target": "<action_target>",
  "parameters": {
    "action": "<action_type>",
    "risk_level": "<low/medium/high>",
    "tier_required": "<tier>",
    "dev_mode": false
  },
  "approval_status": "pending",
  "result": "approval_created",
  "details": "<file_path>"
}
```

### 5. Stop
- Do NOT execute the action
- Return to user with approval file location

## Never

- Never execute sensitive actions
- Never auto-approve (unless DEV_MODE and low-risk auto-approve rules apply)
- Never skip writing approval file
- Never write approval file to Approved/ — it goes to Pending_Approval/ only
- Never reduce risk level for convenience
- Never proceed without DEV_MODE flag check

## Quality Rules

- Proposed Action must be specific enough that human knows exactly what Claude will do
- Content to be Used must show the exact text that will be sent or posted — no paraphrasing
- Risk Assessment must be honest and direct
- Tier Required must match calculated risk level
- Expiration time must be 24 hours from creation
- Never use vague language like "may send" — say "will send"
- Risk score must be explicitly shown

## Action Types Reference

| Action Type | Typical Tier | Requires Approval |
|--------------|--------------|------------------|
| `linkedin_post` | Silver | Always |
| `email_send` (new contact) | Silver | Always |
| `email_send` (known contact, < $50) | Bronze | Auto-approve |
| `email_reply` (known contact) | Bronze | Auto-approve |
| `file_delete` | Silver | Always |
| `file_move` (within vault) | Bronze | Auto-approve |
| `file_move` (outside vault) | Silver | Always |
| `payment` (< $100) | Silver | Always |
| `payment` (> $100) | Gold | Always |
| `payment` (new payee) | Gold | Always |
| `configuration_change` | Gold | Always |
| `bulk_operation` (> 10 items) | Gold | Always |

## Error Handling

### DEV_MODE Detection
- Check for environment variable: `DEV_MODE=true`
- If active, set `dev_mode: true` in approval file
- Log override in JSON audit
- Allow auto-approve based on low-risk rules

### Tier Determination Failures
- If tier cannot be determined from risk score:
  - Default to Silver (safest non-extreme)
  - Log uncertainty to logger
  - Note in approval file

### File Creation Failures
- If Pending_Approval/ does not exist:
  - Create the directory
  - Log directory creation
  - Retry file creation

## Integration Notes

**Works with:**
- classifier skill (to identify SENSITIVE tasks)
- logger skill (for JSON audit logging)
- executor skill (for executing approved actions)

**Enables:**
- Bronze/Silver/Gold tier progression
- Dynamic risk assessment
- DEV_MODE support
- Comprehensive audit trail
- Tiered permission enforcement

## Skill Chaining Pattern

```
SENSITIVE Task → Approval-Writer → Logger → Pending_Approval/
                                                            ↓
                                                      (Human Review)
                                                            ↓
                                                  Approved → Executor → Logger → Done
                                                  Rejected → Logger → Rejected/
```

## Reference

- Building Autonomous FTEs in 2026.md: Section 6.2 (Sandboxing & Isolation - DEV_MODE)
- Building Autonomous FTEs in 2026.md: Section 6.4 (Permission Boundaries)
- logger/SKILL.md: JSON audit format
- silver-vault-processor/SKILL.md: Workflow pattern
