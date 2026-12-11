# Final project requirements checklist

Every requirement in *Final Project Assignment: AI Portfolio Website (Django)*, matched to where this site meets it. The project list follows the instructor's clarification for Django Project III (December 2026): five projects plus a Chatbase assistant that answers questions about Carlos.

**Status:** ✅ done in code · ✍️ done in code, but the content still needs Carlos's real text or files · ⏳ waiting for approval to publish

## Required pages

| Requirement | Status | Where |
|---|---|---|
| Home page | ✅ | `/` · `portfolio/templates/portfolio/home.html` · `views.home` |
| About page | ✅ | `/about/` · `about.html` · `views.about` |
| Projects page | ✅ | `/projects/` · `project_list.html` · `views.project_list` |
| Individual project detail pages | ✅ | `/projects/<slug>/` · `project_detail.html` · `views.project_detail` |
| Skills page | ✅ | `/skills/` · `skills.html` · `views.skills` |
| Resume page | ✅ ✍️ | `/resume/` · `resume.html`: the PDF preview and download appear once a PDF is uploaded in **Profile** |
| Contact page | ✅ | `/contact/` · `contact.html` · `views.contact` · `forms.ContactForm` |

## Django features

| Requirement | Status | Where |
|---|---|---|
| Models | ✅ | `portfolio/models.py`: Project, ProjectImage, Profile, SkillCategory, Skill, Experience, ContactMessage, WorkflowShowcase |
| Views | ✅ | `portfolio/views.py`: one function per page; `portfolio/workflow_views.py`: workflow page, JSON download, demo chat |
| Templates | ✅ | `templates/base.html` (inheritance), page templates, reusable partials in `portfolio/templates/portfolio/partials/` |
| Authentication where appropriate | ✅ | `accounts/` staff sign-in and sign-out; drafts visible only to staff; "Edit in admin" shortcuts; Django admin login; no public registration |

## Required projects (the instructor's list, in his order)

| Project | Status | Detail page |
|---|---|---|
| Chatbot (Chatbase), on the site, not as a project: answers visitors' questions about Carlos | ✅ | "Ask about Carlos" bubble on every page (`templates/partials/_chatbase.html`), a Chatbase agent trained on the live site's 13 public pages from its sitemap. Set `CHATBASE_AGENT_ID` empty on Render to hide it. The old "AI Chatbot" project page is unpublished. |
| n8n Agent Workflow Project: the ACE Handy Man midterm | ✅ | `/projects/ace-handy-man-services/`: interactive workflow viewer and sanitized JSON download |
| LangChain Agent Project: the job search agent built in class | ✅ | `/projects/langchain-agent/`, written from `Documents/Langchain_job_search`; code public at github.com/carlosalvarado0661-ops/langchain-job-search |
| Movie Trailer Project: "The 20th Name" | ✅ | `/projects/movie-trailer/`: plays the YouTube trailer; written from Carlos's class deck; title card as cover, the three posters as screenshots |
| Machine Learning Project: handwritten digits 0-9 with a confusion matrix | ✅ | `/projects/machine-learning/`, written from `ml/ml1.py`; cover and screenshots are that script's own charts |
| Pickleball Project | ✅ | `/projects/gigo-sports/` (GIGO Sports), linking to its live site |

All five are created by `python manage.py seed_portfolio`, published, and listed first on the Projects page. Two real extras follow them: the **n8n Job Search Agent** (`/projects/n8n-agent-workflow/`, with its viewer, download and demo chat) and **Learning Log** (`/projects/learning-log/`). Campus SkillSwap, which is not on the list, is no longer seeded.

✍️ marks the parts that need Carlos's input. The role, challenge and lessons of the LangChain, Machine Learning, Movie Trailer and GIGO Sports pages were drafted from their code and commit history: Carlos should read them and untick *needs review*. The ACE Handy Man role, challenge and lessons come from Carlos (2026-12-10): a solo build; the challenges were consistent agent output and unclear requests; the lessons were specialized agents and grounding the AI in real data. Its cover is the site's own diagram of the workflow.

## Project detail page structure

| # | Required element | Status | On the page | Model field |
|---|---|---|---|---|
| 1 | Project title | ✅ | Page heading (H1) | `title` |
| 2 | One-sentence summary | ✅ | Under the title and on every card | `summary` |
| 3 | Business problem | ✅ ✍️ | Section 01 | `business_problem` |
| 4 | Tools used | ✅ ✍️ | Section 03, plus technology tags in the header | `tools_used`, `tech_tags` |
| 5 | Key features | ✅ ✍️ | Section 04 | `key_features` |
| 6 | Your role / contribution | ✅ ✍️ | Section 05 | `contribution` |
| 7 | Biggest challenge | ✅ ✍️ | Section 06 | `challenge` |
| 8 | What you learned | ✅ ✍️ | Section 07 | `lessons_learned` |
| 9 | Screenshot or visual | ✅ ✍️ | Header image and section 08 gallery (line illustration until a screenshot is uploaded) | `cover_image`, `ProjectImage` |
| 10 | GitHub or demo link (if available) | ✅ ✍️ | Header buttons and section 10 | `github_url`, `demo_url` |

The page also includes a solution overview (section 02) and business value (section 09), a breadcrumb, a project-facts sidebar, and previous / next navigation. The two n8n projects add *Workflow Architecture* (with the interactive viewer and a list of every node) and *Technical Explanation*, and the Job Search Agent adds a *Live Demo* section, so their section numbers shift.

## Database requirements

| Suggested field | Status | Project model field |
|---|---|---|
| title | ✅ | `title` (plus `slug` for the URL) |
| summary | ✅ | `summary` |
| description | ✅ | `description` |
| category | ✅ | `category` (drives the filters), `eyebrow`, `project_type` |
| tools_used | ✅ | `tools_used`, `tech_tags` |
| challenges | ✅ | `challenge` |
| lessons_learned | ✅ | `lessons_learned` |
| image | ✅ | `cover_image` plus the `ProjectImage` gallery |
| links | ✅ | `github_url`, `demo_url` |
| Optional: Skills model | ✅ | `SkillCategory`, `Skill` (linked to projects) |
| Optional: Experience model | ✅ | `Experience` (education, work, certifications) |

## Design expectations

| Requirement | Status | How |
|---|---|---|
| Clean and professional | ✅ | White and Baylor-green design system following the two mockups |
| Consistent styling (Bootstrap recommended) | ✅ | Bootstrap 5.3 with one central stylesheet of CSS variables (`site.css`) |
| Easy to navigate | ✅ | Sticky navigation with active-page marker, mobile menu, breadcrumbs, previous / next, footer links |
| Clearly present information | ✅ | Numbered case-study sections, on-page index, consistent cards |
| Visual elements | ✅ ✍️ | Cover banner, profile photo, project illustrations and screenshots (upload real screenshots and the headshot) |
| Responsive | ✅ | Checked at 1600, 768 and 390 px wide, including the workflow viewer, the demo chat and its job cards |

## Submission

| Requirement | Status | Next step |
|---|---|---|
| GitHub repository link | ⏳ | Create the GitHub repository and push. Waiting for Carlos's approval. |
| Live deployment link (Render) | ⏳ | Deploy with `render.yaml` (Starter plan with disk). Waiting for Carlos's approval. |

## Beyond the assignment (optional)

**GIGO Sports** (`/projects/gigo-sports/`, now the required Pickleball project) links to its live Render site and its GitHub repository. Its content comes from its own README, brief, code and git history. GIGO Sports and Learning Log use screenshots of their own live sites as cover images (taken 2026-12-08, stored in `portfolio/seed_media/covers/` and attached by `seed_portfolio`). Their role, challenge and lessons sections were drafted from the code and commit history: Carlos should read and adjust them, then untick *needs review*. Its GitHub repository was made public on 2026-12-10.

The following three projects exist as **unpublished drafts**, so visitors never see them:
- Fundación Kinal: RFID Attendance System, AI Meeting Intelligence (FastAPI, Ollama, Docker), Library Management System (microservices, REST APIs)

Complete each draft in the admin, then tick *published* to list it under "Professional & Independent Projects".

## n8n workflow showcase

| Request | Status | Where |
|---|---|---|
| Interactive, read-only workflow viewer with zoom, pan and full screen; no account needed | ✅ | n8n's official `<n8n-demo>` component, loaded only when the viewer scrolls into view, checked with a subresource-integrity hash |
| Fallback if the viewer fails | ✅ | Static diagram drawn from the same workflow file, plus an optional uploaded screenshot |
| Sanitized copies for public display; originals git-ignored | ✅ | `portfolio/workflows/`, `manage.py sanitize_workflow`, `.gitignore` → `n8n_workflows/` |
| Sanitized JSON download | ✅ | `/projects/<slug>/workflow.json`, re-checked for leaks on every request |
| Live Job Search Agent chat | ✅ ⏳ | Works now in clearly labelled demonstration mode. Goes live once the n8n Cloud demo workflow is set up (`docs/N8N_LIVE_DEMO.md`). No purchase made. |
| Credentials and endpoint kept server-side; rate limits and validation | ✅ | `job_search_demo.py`, `workflow_views.py`, `ratelimit.py` |
| Personal Google Sheets and private n8n protected | ✅ | The demo uses a separate workflow (`docs/n8n/job-search-demo-workflow.json`) with no Google Sheets node, behind a secret header |

## Before the mock interview: content to add in `/admin/`

1. **Profile:** upload the headshot and résumé PDF; add your LinkedIn URL and public email; write the short bio, introduction, entrepreneurial interests and approach.
2. **Each course project:** replace every `[Placeholder …]` text, upload a cover screenshot (and more in the screenshot table), add GitHub or demo links, then untick *needs review*. For the n8n Job Search Agent, the role, challenge and lessons sections still need your words.
3. **Timeline:** fill in role, dates and bullets for Kumho Tire Mexico, Fundación Kinal and MIZPA S.A. / Vital Car Service, then tick *published*. Add certifications if you have any.
4. **Skills:** review the suggested list and delete or add skills as needed.
5. **Optional, about a week before:** turn on the live Job Search Agent demo with the n8n Cloud trial (`docs/N8N_LIVE_DEMO.md`).

## Verification run

- `manage.py check`: no issues
- `manage.py check --deploy` with the production settings: no issues (three checks silenced on purpose, as explained in `settings.py`)
- `manage.py makemigrations --check`: no missing migrations
- `manage.py test`: 128 tests pass
- `collectstatic` with WhiteNoise's manifest storage: succeeds
- Production-mode smoke test:
  - HTTP redirects to HTTPS
  - every page returns 200
  - the styled 404 page works
  - the résumé PDF is served and embeddable
  - the contact form stores messages
- n8n showcase (8 December 2026):
  - the interactive viewer opens both workflows; the static fallback appears when the component's CDN is blocked or its integrity hash does not match
  - the full-page workflow view works
  - demonstration-mode chat: example prompts, labelled sample cards and *New conversation* work at 1600, 768 and 390 px
  - live mode tested end to end against a local stand-in for the n8n webhook: the secret header is sent, the URL and secret never reach the page, HTML and unsafe links are removed, redirects are refused, and a wrong secret shows a friendly error
  - both public JSON downloads pass the leak check
