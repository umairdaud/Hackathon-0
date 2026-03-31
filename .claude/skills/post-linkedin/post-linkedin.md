---
name: post-linkedin
description: Post content to LinkedIn using Playwright MCP after human approval. This skill handles the actual posting workflow when an approved LinkedIn post appears in Approved/ folder. Use when user says "post to LinkedIn" or when processing an approved LinkedIn post.
---

# Post to LinkedIn Skill

This skill posts content to LinkedIn using Playwright MCP after human approval has been granted. It follows the Silver Tier human-in-the-loop pattern.

**Working directory:** `/mnt/d/Q4 - Updated/Hackathons/Hackathon 0/Bronze/AI_Employee_Vault`

## When to use

- When an approved LinkedIn post file appears in `Approved/` folder
- When user says "post this to LinkedIn" or "post to LinkedIn"
- When processing approved files in the Silver workflow

## Steps to follow

### 1. Locate approved LinkedIn post
- Use `Glob` to find files in `Approved/` matching pattern: `APPROVED_LINKEDIN_*.md` or `APPROVAL_LINKEDIN_*.md`
- Select the file to process (usually the most recent one not yet processed)

### 2. Read the approved file
- Read the full content of the approved file
- Extract:
  - Original task details
  - Post content to share
  - Authentication method (A/B/C) from filename if present
  - Any specific instructions

### 3. Extract post content
Parse the approved file to find the actual LinkedIn post content:

**Look for:**
- Section titled "Post Content" or similar
- Content after YAML frontmatter
- The actual text/markdown to be posted

**Extract:** Clean post content without metadata, headers, or instructions

### 4. Determine authentication method
From the filename or file content, identify which auth method to use:

| Method | Filename pattern | Description |
|---------|------------------|-------------|
| A | `APPROVED_LINKEDIN_*_A.md` | Manual login - prompt for credentials |
| B | `APPROVED_LINKEDIN_*_B.md` | Browser session - headful browser |
| C | `APPROVED_LINKEDIN_*_C.md` | Saved session - load from file |
| Default | `APPROVED_LINKEDIN_*.md` (no suffix) | Use saved session or prompt user |

### 5. Use Playwright MCP to post

**Step 5a: Check if Playwright MCP is available**
- Verify Playwright MCP server is configured and accessible
- Check `.mcp.json` for playwright configuration

**Step 5b: Execute LinkedIn posting via Playwright**
Use Playwright MCP to:
1. Navigate to LinkedIn (https://www.linkedin.com)
2. Handle login based on auth method:
   - **Method A (Manual):** Prompt for email/password, fill form, submit
   - **Method B (Browser):** Launch headful browser, wait for user to log in manually
   - **Method C (Saved):** Load credentials from `.linkedin_credentials.json` in vault, fill form, submit
3. Navigate to post composer
4. Fill the post content
5. Click the "Post" button
6. Wait for post to complete
7. Extract post ID from resulting URL (pattern: /activity/([0-9]+))

### 6. Log the post
Create or update `Logs/linkedin_approved_posts.json`:

```json
{
  "<approved_filename>": {
    "timestamp": "<ISO-8601 timestamp>",
    "post_id": "<extracted_post_id>",
    "status": "posted",
    "auth_method": "A|B|C",
    "post_content_preview": "<first 100 chars>"
  }
}
```

### 7. Create result file
Create `Done/RESULT_<original_filename>.md` with:

```markdown
---
type: linkedin_post_result
original_task: <original_filename>
post_id: <extracted_post_id>
posted_at: <ISO-8601 timestamp>
status: success
---

# LinkedIn Post Result

Post successfully published to LinkedIn.

## Details
- **Post ID:** `<post_id>`
- **Post URL:** https://www.linkedin.com/posts/<post_id>
- **Posted at:** `<timestamp>`
- **Auth Method:** <A|B|C>

## Post Content
<The actual content that was posted>
```

### 8. Move approved file to Done
- Move the original approved file from `Approved/` to `Done/`
- This indicates the post has been processed

### 9. Update Dashboard
- Update `Dashboard.md` with the LinkedIn post activity
- Increment "Posts Published" counter if it exists

## Important rules

**DO:**
- Only post files that have been approved (moved to `Approved/`)
- Use Playwright MCP for actual browser automation
- Log all posts to `Logs/linkedin_approved_posts.json`
- Create result file in `Done/`
- Move approved file to `Done/` after processing
- Handle all three authentication methods
- Extract and verify post ID from LinkedIn

**DO NOT:**
- Post content that hasn't been approved
- Use simulated posting (unless DRY_RUN=true in .env)
- Skip authentication handling
- Delete the approved file without creating result
- Modify post content without permission

## Error handling

If posting fails:
1. Log the error with full details in `Logs/linkedin_posts.json`
2. Create `Done/RESULT_<original_filename>_FAILED.md` with error details
3. Keep approved file in `Approved/` so it can be retried
4. Inform user of the failure

## Authentication methods

### Method A: Manual Login
- Prompt user: "LinkedIn Email:" and "LinkedIn Password:"
- Use Playwright to fill and submit the login form
- **Warning:** Consider using `getpass` module for secure password input

### Method B: Browser Session
- Launch headful browser (not headless)
- Navigate to LinkedIn login page
- Display browser to user
- Wait 60-120 seconds for user to complete login manually
- Proceed with posting once logged in

### Method C: Saved Session
- Check for `.linkedin_credentials.json` in vault root
- Format:
  ```json
  {
    "email": "user@example.com",
    "password": "encrypted_or_plaintext_password"
  }
  ```
- Load credentials and auto-fill login form
- **Note:** For production, credentials should be encrypted or stored in keychain

## Configuration

Required environment variables (in `.env`):
```bash
LINKEDIN_URL=https://www.linkedin.com
LINKEDIN_HEADLESS=false
DRY_RUN=false
```

MCP server must be configured in `.mcp.json`:
```json
{
  "mcpServers": {
    "playwright": {
      "command": "npx",
      "args": ["-y", "@executeautomation/playwright-mcp-server"]
    }
  }
}
```

## Example invocation

`/post-linkedin` – processes approved LinkedIn post and publishes to LinkedIn

## Notes

- This skill implements Silver Tier requirement #3: "Automatically Post on LinkedIn"
- Always requires human approval via Approved/ folder
- Uses Playwright MCP for actual browser automation
- Supports three authentication methods for flexibility
- Logs all posts for audit trail
