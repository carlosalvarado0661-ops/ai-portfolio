# Carlos Alvarado — AI Portfolio

A Django portfolio that presents my AI course projects as business case studies.
Finance & Management Information Systems · Baylor University · Class of 2027.

> **Live site:** _add the Render URL here after the first deploy_
> **Business meets technology:** every project page explains the business problem, the solution, my role, the hardest challenge, what I learned, and the business value.

## What's inside

| Page | URL | What it shows |
|---|---|---|
| Home | `/` | LinkedIn-style profile header (cover banner, photo, links), three featured projects, areas of expertise, about and experience previews, contact call to action |
| About | `/about/` | Introduction, interests, approach to business problems, education and experience timeline |
| Projects | `/projects/` | All case studies, filterable by category, in two groups: AI course projects first, then professional and independent projects |
| Project detail | `/projects/<slug>/` | A ten-section case study with breadcrumb, technology tags, screenshots, GitHub / demo links, and previous / next navigation |
| Skills | `/skills/` | Skills grouped by discipline, each linked to the projects that use it (no percentage bars or star ratings) |
| Résumé | `/resume/` | Education, experience, skills, selected projects, certifications, plus an embedded PDF with a download button once a PDF is uploaded |
| Contact | `/contact/` | Email / LinkedIn / GitHub links and a validated, CSRF-protected contact form with spam protection |

Everything on these pages comes from the database and is edited in the Django admin (`/admin/`). No code changes are needed to update content.

## Tech stack

- **Django 6.1** (Python 3.14): models, function-based views, template inheritance, admin, authentication
- **Bootstrap 5.3** (through `django-bootstrap5`) plus a custom design system in `portfolio/static/portfolio/css/site.css`
- **Inter** font and **Bootstrap Icons**
- **SQLite** on a Render persistent disk (PostgreSQL supported through `DATABASE_URL`)
- **WhiteNoise** for static files and **Gunicorn** as the web server on Render

## How the code is organized

```
portfolio_site/        project settings, top-level URLs, WSGI, deploy helpers
portfolio/             the portfolio app
  models.py            Project, ProjectImage, Profile, SkillCategory, Skill, Experience, ContactMessage
  views.py             one function per page; drafts are visible only to staff
  admin.py             how each model is edited in /admin/
  forms.py             contact form (with a honeypot field against bots)
  seed_data.py         starting content: the six course projects, skills, timeline
  management/commands/seed_portfolio.py   loads seed_data.py without overwriting edits
  context_processors.py  profile + navigation available to every template
  templates/portfolio/   one template per page, plus partials/ (cards, banner, timeline…)
  static/portfolio/      site.css, favicon, placeholder avatar
  tests/               51 tests: models, pages, contact form, seed command, admin
accounts/              staff sign-in and sign-out (no public registration)
templates/             base layout, nav, footer, SEO tags, error pages (404, 403, 500)
```

**How a request flows:** `portfolio_site/urls.py` → `portfolio/urls.py` → a view in `portfolio/views.py` queries the models → renders a template that extends `templates/base.html`.

**Data model in one sentence each:**
- `Project` holds one case study: summary, category, the ten case-study sections, cover image, links, and featured / published / order flags.
- `ProjectImage` adds more screenshots to a project.
- `Profile` is a single record with my name, photo, banner text, résumé PDF, and links.
- `SkillCategory` and `Skill` group skills, and each skill links to projects.
- `Experience` holds the timeline: education, work, and certifications.
- `ContactMessage` stores every message sent through the contact form.

**Authentication where it matters:** visitors never need an account. A staff user who signs in at `/accounts/login/` can preview unpublished projects, sees "Edit in admin" shortcuts and placeholder notices, and manages everything in `/admin/`.

## Run it locally (Windows PowerShell)

Run these from the project folder. They use the virtual environment in `.\djangovenv`.

```powershell
# 1. Install dependencies
.\djangovenv\Scripts\python.exe -m pip install -r requirements.txt

# 2. Create the database tables
.\djangovenv\Scripts\python.exe manage.py migrate

# 3. Load the starting content (safe to repeat: it never overwrites your edits)
.\djangovenv\Scripts\python.exe manage.py seed_portfolio

# 4. Create your admin account
.\djangovenv\Scripts\python.exe manage.py createsuperuser

# 5. Run the tests
.\djangovenv\Scripts\python.exe manage.py test

# 6. Start the site, then open http://127.0.0.1:8000/ (admin: http://127.0.0.1:8000/admin/)
.\djangovenv\Scripts\python.exe manage.py runserver
```

Locally no environment variables are needed: debug mode is on, the database is `db.sqlite3`, uploads go to `media/`, and email is printed to the terminal.

## Managing content (Django admin)

| To… | Go to |
|---|---|
| Edit a project, add screenshots, or set GitHub / demo links | **Projects** → pick the project. Each case-study field is one section of the page. Add more screenshots in the table at the bottom. |
| Feature, publish, or reorder projects | **Projects** list: edit the *featured*, *published*, and *display order* columns in place, then **Save** |
| Change your photo, banner, résumé PDF, or links | **Profile** |
| Edit skills or link them to projects | **Skill categories** (skills inline) or **Skills** |
| Add education, jobs, or certifications | **Timeline (education & experience)**. An entry shows on the site only when *published* is ticked. |
| Read contact messages | **Contact messages** |

Seeded text that still needs your input starts with `[Placeholder` and appears greyed out with a gold bar on the site. Projects still holding placeholders are flagged **needs review** (visible to you only). Untick it once the text is final.

Uploads accept JPG / PNG / WebP images and PDF résumés, up to 5 MB each.

## Deploying to Render

The same code runs locally and on Render. On Render (which sets `RENDER=true`) the live settings switch on: HTTPS only, secure cookies, HSTS, WhiteNoise static files, and production checks. The site refuses to start with debug on or without its own secret key.

**Why a persistent disk:** uploaded screenshots, the headshot, and the résumé must survive redeploys. A Render web service's own filesystem is wiped on every deploy, so this setup keeps both the SQLite database and the uploads on a **1 GB persistent disk** mounted at `/var/data`. Disks need a paid instance type (the Blueprint uses **Starter**). Check Render's current prices before creating the service.

### First deploy

1. Push this repository to GitHub.
2. On Render choose **New → Blueprint** and select the repository. `render.yaml` creates the web service, the disk, and these settings:

   | Variable | Value | Notes |
   |---|---|---|
   | `DJANGO_SECRET_KEY` | generated by Render | never stored in git |
   | `DJANGO_DEBUG` | `0` | required |
   | `PYTHON_VERSION` | `3.14.5` | |
   | `DJANGO_SQLITE_PATH` | `/var/data/db.sqlite3` | database on the disk |
   | `DJANGO_MEDIA_ROOT` | `/var/data/media` | uploads on the disk |
   | `WEB_CONCURRENCY` | `2` | Gunicorn workers |

3. Render runs `build.sh` (install packages, collect static files), then `start.sh` (migrate, `seed_portfolio`, start Gunicorn). Migrations run at start-up because the disk is mounted only while the service runs.
4. Open the service's **Shell** tab and create your admin account:
   ```bash
   python manage.py createsuperuser
   ```
5. Visit `https://<your-service>.onrender.com/admin/` and fill in your content.

### Optional settings

| Variable | Purpose |
|---|---|
| `DJANGO_ALLOWED_HOSTS` | Extra domain names, comma-separated (for a custom domain). The `onrender.com` name is added automatically. |
| `DATABASE_URL` | Use PostgreSQL instead of SQLite, e.g. a Render or Neon database. No code change needed. |
| `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`, `EMAIL_USE_TLS` | SMTP server for contact-form notifications |
| `DJANGO_FROM_EMAIL` | Sender address for notifications |
| `CONTACT_NOTIFY_EMAIL` | Where notifications go (defaults to the public email on the Profile) |
| `CONTACT_RATE_LIMIT` | Contact messages allowed per visitor per hour (default 5) |
| `DJANGO_HSTS_SECONDS` | HSTS duration (default one hour; raise it once the site is settled) |

**Email:** contact messages are always saved and readable in the admin. Email notifications are **not configured yet**. Once SMTP settings are added, send a test message and confirm it arrives before relying on it.

### Updating the live site

Push to `main` and Render redeploys automatically. The database and uploads on the disk are kept. Render briefly stops the old instance before starting the new one (services with a disk cannot run two instances at once), so expect a few seconds of downtime per deploy.

**Backups:** check that Render's snapshots are enabled for the disk on the service's **Disks** page. For an extra copy, download the database from the Shell before big changes.

## Security notes

- No secrets in the repository: the production secret key is generated by Render, and SMTP credentials come from environment variables.
- HTTPS redirect, secure cookies, HSTS, `nosniff`, a strict referrer policy, and `X-Frame-Options: DENY` on every page. Uploaded files allow same-origin framing only, so the résumé PDF can be previewed.
- The contact form is CSRF-protected, validated, rate-limited per visitor, and has a honeypot field. No IP addresses are stored.
- Uploads are limited by type and size, and a PDF must really be a PDF.
- There is no public registration. Sign-in is for the site owner.

## What changed from the Learning Log project

This repository started as a copy of my Django Learning Log project. These parts were kept: the Django project structure, template inheritance, Bootstrap integration (upgraded from Bootstrap 4 to 5), and authentication (reduced to staff sign-in).

These parts were removed or replaced:
- The Topic / Entry models, views, forms and templates
- Public registration
- The hard-coded secret key and Render host
- The copied database and its git history

The original Learning Log project was not modified.
