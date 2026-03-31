---
type: result
original_task: silver_test
created: 2026-03-31T22:30:00Z
completed: 2026-03-31T22:35:00Z
---

# Response

## AI Employee Architecture Summary

### 1. The Brain (Reasoning Engine)
**Claude Code** - The central intelligence that processes tasks, makes decisions, and coordinates all other components. It reads tasks, classifies them, routes to appropriate handlers, and ensures proper execution. Acts as the "senior employee" who figures out how to solve problems.

### 2. The Memory/GUI (Dashboard)
**Obsidian (Local Markdown)** - Serves as both long-term memory and user interface. Stores all tasks, results, plans, approvals, and system status in markdown files. The Dashboard.md provides real-time visibility into:
- Pending tasks and approvals
- System health and metrics
- CEO Briefing with business analytics
- Recent activity log

### 3. The Senses (Watchers)
**Lightweight Python Scripts** - Background monitoring scripts that detect external events and create actionable tasks. Examples:
- **Gmail Watcher**: Monitors for new urgent emails
- **WhatsApp Watcher**: Listens for keywords like "urgent", "invoice", "payment"
- **File System Watcher**: Detects files dropped into Inbox/
- **Scheduler**: Triggers scheduled tasks (daily briefing, weekly audit)

### 4. The Hands (MCP Servers)
**Model Context Protocol (MCP) Servers** - External action handlers that allow the AI to interact with outside systems safely. Each MCP server provides specific capabilities:
- **Email MCP**: Send, draft, and search emails
- **Browser MCP**: Navigate websites, fill forms, click buttons
- **Calendar MCP**: Create and update events
- **Slack MCP**: Send messages and read channels

## Architecture Flow:

```
Watchers (Senses) → Needs_Action/ → Claude Code (Brain) →
                                                    ↓ Plans/ or Pending_Approval/
                                                    ↓
                                            Human approval (if needed)
                                                    ↓
                                                Approved/
                                                    ↓
                                            Executor (Hands) → Done/
```

This architecture enables continuous, autonomous operation while maintaining human oversight for sensitive actions through the approval workflow.
