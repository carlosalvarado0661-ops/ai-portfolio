# Final project requirements checklist

Every requirement in *Final Project Assignment: AI Portfolio Website (Django)*, matched to where this site meets it.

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
| Models | ✅ | `portfolio/models.py`: Project, ProjectImage, Profile, SkillCategory, Skill, Experience, ContactMessage |
| Views | ✅ | `portfolio/views.py`: one function per page |
| Templates | ✅ | `templates/base.html` (inheritance), page templates, reusable partials in `portfolio/templates/portfolio/partials/` |
| Authentication where appropriate | ✅ | `accounts/` staff sign-in and sign-out; drafts visible only to staff; "Edit in admin" shortcuts; Django admin login; no public registration |

## Required projects (each with its own detail page)

| Project | Status | Detail page |
|---|---|---|
| Chatbot Project | ✅ ✍️ | `/projects/ai-chatbot/` |
| n8n Agent Workflow Project | ✅ ✍️ | `/projects/n8n-agent-workflow/` |
| LangChain Agent Project | ✅ ✍️ | `/projects/langchain-agent/` |
| Google AI Studio Media Project | ✅ ✍️ | `/projects/ai-studio-media/` |
| Machine Learning Project (scikit-learn) | ✅ ✍️ | `/projects/machine-learning/` |
| Campus SkillSwap Django Project | ✅ ✍️ | `/projects/campus-skillswap/` |

All six are created by `python manage.py seed_portfolio` and are published.

✍️ marks the parts that need Carlos's input. Tools, features and the solution overview of the LangChain, Machine Learning and n8n projects were filled in from their source code. Every other field is a clearly marked placeholder for Carlos to write.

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

The page also includes a solution overview (section 02) and business value (section 09), a breadcrumb, a project-facts sidebar, and previous / next navigation.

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
| Responsive | ✅ | Checked at 1600, 768 and 390 px wide |

## Submission

| Requirement | Status | Next step |
|---|---|---|
| GitHub repository link | ⏳ | Create the GitHub repository and push. Waiting for Carlos's approval. |
| Live deployment link (Render) | ⏳ | Deploy with `render.yaml` (Starter plan with disk). Waiting for Carlos's approval. |

## Beyond the assignment (optional)

The following four projects exist as **unpublished drafts**, so visitors never see them:
- Fundación Kinal: RFID Attendance System, AI Meeting Intelligence (FastAPI, Ollama, Docker), Library Management System (microservices, REST APIs)
- GIGO Sports (independent)

GIGO Sports' problem statement and features come from its own README and brief. Complete each draft in the admin, then tick *published* to list it under "Professional & Independent Projects".

## Before the mock interview: content to add in `/admin/`

1. **Profile:** upload the headshot and résumé PDF; add your LinkedIn URL and public email; write the short bio, introduction, entrepreneurial interests and approach.
2. **Each of the six projects:** replace every `[Placeholder …]` text, upload a cover screenshot (and more in the screenshot table), add GitHub or demo links, then untick *needs review*.
3. **Timeline:** fill in role, dates and bullets for Kumho Tire Mexico, Fundación Kinal and MIZPA S.A. / Vital Car Service, then tick *published*. Add certifications if you have any.
4. **Skills:** review the suggested list and delete or add skills as needed.

## Verification run

- `manage.py check`: no issues
- `manage.py check --deploy` with the production settings: no issues (three checks silenced on purpose, as explained in `settings.py`)
- `manage.py makemigrations --check`: no missing migrations
- `manage.py test`: 53 tests pass
- `collectstatic` with WhiteNoise's manifest storage: succeeds
- Production-mode smoke test:
  - HTTP redirects to HTTPS
  - every page returns 200
  - the styled 404 page works
  - the résumé PDF is served and embeddable
  - the contact form stores messages
