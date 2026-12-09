# n8n workflow showcase: design

Date: 8 December 2026 · Status: approved and implemented

## Goal

Show two n8n projects in the portfolio as case studies with an interactive workflow
viewer, plus a Job Search Agent chat. Never publish credentials, private
identifiers or personal data.

## Decisions (made by Carlos)

1. The **Job Search Agent** is the required "n8n Agent Workflow" course project (slug
   `n8n-agent-workflow` kept).
2. **MidTerm2** becomes the "ACE Handy Man Multi-Agent Workflow" course project, listed
   after the six required projects. ACE is described neutrally as "the ACE Handy Man
   Services scenario".
3. The automation category is named **AI & Automation**.
4. Both projects offer a **sanitized JSON download**.
5. Hosting: build in demonstration mode now; start the n8n Cloud trial about a week before
   the mock interview; pay for Starter only if the demo should stay live afterwards. No
   purchase without approval.

## Architecture

- **Sanitizing** (`portfolio/n8n.py`, `manage.py sanitize_workflow`):
  - Keeps only the name, nodes, connections and execution order.
  - Removes credentials, webhook IDs, instance and version IDs, pinned data and cached
    links.
  - Replaces spreadsheet IDs, Google links and real email addresses with placeholders.
  - A leak check must pass before a file is written, shown or downloaded.
  - The originals stay in the git-ignored `n8n_workflows/`.
- **Data:** a `WorkflowShowcase` model, one-to-one with `Project`, holds:
  - the workflow file
  - the architecture and technical text
  - an optional fallback screenshot
  - the download switch
  - the live-demo type
- **Viewer:**
  - n8n's official `<n8n-demo>` web component, pinned to version 1.0.20 with an integrity
    hash and loaded only when the viewer scrolls into view.
  - A static diagram drawn on the server from the same file is shown while it loads and
    whenever it fails.
  - Full screen uses the browser's Fullscreen API, with a full-page view as the fallback.
- **Demo chat:**
  - The browser posts to Django (`/projects/<slug>/demo/chat/`, JSON plus CSRF).
  - Django validates the message, applies limits, and calls the n8n webhook with a secret
    header.
  - It cleans the answer: plain text, at most 10 jobs, Adzuna HTTPS links only.
  - Without the two environment variables it returns labelled sample results
    (demonstration mode).
- **Demo workflow** (`docs/n8n/job-search-demo-workflow.json`):
  - A separate copy for n8n Cloud: Webhook with Header Auth → AI Agent (same model, Adzuna
    tool and parser) → Respond to Webhook.
  - No Google Sheets node, a job-search-only scope rule, fewer agent steps, and successful
    runs not saved.

## Protection

| Risk | Control |
|---|---|
| Private IDs or credentials in public files | Sanitizer, leak check on write, display and download; originals git-ignored |
| Endpoint or secret exposed | Kept in environment variables; never rendered; redirects never followed |
| Abuse and cost | 10 messages per visitor per hour, 60 a day site-wide, 12 per conversation, 500 characters each; OpenAI project budget |
| Writing to personal spreadsheets | Demo workflow has no Google Sheets node; personal n8n not exposed |
| Unsafe content from the agent | Tags stripped, text inserted with `textContent`, links limited to Adzuna over HTTPS |
| Slow agent blocks the site | Gunicorn threads; 45-second limit with a friendly timeout message |

## Testing

- Unit and view tests (109 in total) cover:
  - the sanitizer, the leak check, the command and the diagram layout
  - the pages and downloads
  - the demo endpoint: modes, limits, validation, failures and redirects
- Browser checks at 1600, 768 and 390 px.
- A fallback check with the CDN blocked and with a wrong integrity hash.
- An end-to-end test of live mode against a local stand-in webhook.

## Open items (need Carlos)

- Role, challenge and lessons text for both n8n projects.
- Optional screenshots.
- n8n Cloud trial and setup (`docs/N8N_LIVE_DEMO.md`), and the two Render variables.
- Approval to commit, push and deploy.
