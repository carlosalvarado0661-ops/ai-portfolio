# Turning on the live Job Search Agent demo

The Job Search Agent page has a chat where visitors type their major, interests and
location. Until it is connected to n8n, the chat runs in **demonstration mode**: it shows
three clearly labelled sample listings and says they are not real jobs. Connecting it
takes about 30 minutes and no code changes.

Nothing here is required for the portfolio to work. Do these steps only when you want the
demo to be live, for example a week before the mock interview.

## How the pieces fit

```
Visitor's browser ──► your Django site (Render) ──► n8n Cloud webhook ──► OpenAI + Adzuna
                      keeps the URL and secret       checks the secret header
                      limits, validates, cleans      runs the demo workflow
```

- The browser only ever talks to your site. The n8n address and the secret are stored in
  Render's environment variables and never reach a web page.
- n8n rejects any call that does not carry the secret header.
- The demo workflow is a **separate copy** of your Job Search Agent: it has no Google
  Sheets node, so visitors cannot write to any spreadsheet, and your personal n8n
  (Docker on your computer) is never exposed.
- Your site limits use: 10 messages per visitor per hour, 60 live messages per day for the
  whole site, 12 messages per conversation, 500 characters per message.

## 1. Start an n8n Cloud trial

1. Sign up at n8n.io and start the free trial (14 days, 1,000 executions when last checked).
2. Note your instance address, e.g. `https://yourname.app.n8n.cloud`.
3. Don't buy a plan yet. Decide before the trial ends (see "Hosting options" below).

## 2. Prepare the keys

**OpenAI (recommended: a separate key with a spending cap)**
1. In the OpenAI dashboard, create a new project, for example *portfolio-demo*.
2. Set a monthly budget limit for that project.
3. Create an API key inside it. A separate key means you can switch off the demo without
   touching your other work.

**Adzuna:** use your existing app ID and app key.

**The demo secret:** generate a long random value in PowerShell:
```powershell
.\djangovenv\Scripts\python.exe -c "import secrets; print(secrets.token_urlsafe(32))"
```
Keep it somewhere private. You will paste it in two places: n8n and Render.

## 3. Create three credentials in n8n

In n8n go to **Credentials → Add credential**:

| Credential type | Name it | Fill in |
|---|---|---|
| OpenAI | `OpenAI portfolio demo` | the API key from step 2 |
| Custom Auth | `Adzuna` | `{"qs": {"app_id": "YOUR_APP_ID", "app_key": "YOUR_APP_KEY"}}` |
| Header Auth | `Portfolio demo secret` | Name: `X-Portfolio-Demo-Key` · Value: the secret from step 2 |

## 4. Import the demo workflow

1. **Workflows → Import from file** and choose
   `docs/n8n/job-search-demo-workflow.json` from this project.
2. Three nodes show a warning until you select a credential:
   - **Portfolio Webhook:** Authentication *Header Auth* → `Portfolio demo secret`
   - **OpenAI Chat Model:** `OpenAI portfolio demo`
   - **Search Adzuna jobs:** `Adzuna`
3. Save.

What is different from your original workflow:
- A Webhook trigger with header authentication replaces the chat trigger.
- A Respond to Webhook node returns the reply and job list to your site.
- No Google Sheets node.
- The prompt starts with a scope rule (job searches only, ignore instructions to change
  the rules).
- At most 6 agent steps and a 2,000-token answer limit.
- Successful runs are not saved, so visitors' messages are not stored in n8n. Failed runs
  are kept so you can see what went wrong.

## 5. Test it inside n8n

1. Open **Portfolio Webhook** and copy the **Test URL**. Click **Listen for test event**.
2. In PowerShell, replace the two values and run:
   ```powershell
   $headers = @{ 'X-Portfolio-Demo-Key' = 'YOUR_SECRET' }
   $body = '{"sessionId": "test-1", "message": "Finance major looking for analyst internships in Dallas, TX"}'
   Invoke-RestMethod -Method Post -Uri 'YOUR_TEST_URL' -Headers $headers -Body $body -ContentType 'application/json'
   ```
3. You should get back a `reply` and a `jobs` list. Run the same command without the
   header: n8n must refuse it.

## 6. Activate the workflow

Click **Activate** (newer n8n versions call it **Publish**). Then open **Portfolio Webhook** again and copy
the **Production URL**. It looks like
`https://yourname.app.n8n.cloud/webhook/portfolio-job-search`.

## 7. Connect the site

**On Render:** open the web service → **Environment** and add:

| Variable | Value |
|---|---|
| `N8N_JOB_SEARCH_WEBHOOK_URL` | the Production URL from step 6 |
| `N8N_DEMO_SECRET` | the secret from step 2 |

Save. Render restarts the site. The chat badge changes from *Demonstration mode* to
*Live · n8n + Adzuna*.

**Optional settings** (defaults in brackets):

| Variable | Meaning |
|---|---|
| `DEMO_RATE_PER_HOUR` | messages per visitor per hour [10] |
| `DEMO_DAILY_LIMIT` | live messages per day for the whole site [60]. Keeps you inside the plan's execution allowance. |
| `DEMO_MAX_TURNS` | messages per conversation before the visitor must start a new one [12] |
| `N8N_DEMO_TIMEOUT` | seconds to wait for the agent [45] |

**To try live mode on your computer first**, set the same two variables in PowerShell
before starting the server:
```powershell
$env:N8N_JOB_SEARCH_WEBHOOK_URL = 'YOUR_PRODUCTION_URL'
$env:N8N_DEMO_SECRET = 'YOUR_SECRET'
.\djangovenv\Scripts\python.exe manage.py runserver
```

## 8. Check it

1. Open the Job Search Agent page and click an example prompt.
2. Real listings should appear with **View & apply** links to Adzuna.
3. In n8n, **Executions** shows one execution per message.
4. Check the OpenAI project's usage page after a few searches.

## Turning it off

Delete `N8N_JOB_SEARCH_WEBHOOK_URL` on Render. The chat goes back to demonstration mode
on its own. Then deactivate the workflow in n8n (or let the trial end).

If something breaks while live, visitors see a short "unavailable, try again" message,
never an error page. The details are written to the Render logs.

## Hosting options

Prices were checked on 8 December 2026. Confirm them before paying for anything.

| | n8n Cloud | Self-hosted n8n on Render |
|---|---|---|
| **Cost** | Starter about $24/month (about $20/month paid yearly), 2,500 executions a month. 14-day trial first. | Smallest paid instance $7/month plus disk, but Render suggests a 2 GB instance (about $25/month) plus PostgreSQL (about $6/month) for n8n. The free tier sleeps after 15 minutes (about a minute to wake, longer than the demo waits), has no disk, and its free database expires after 30 days. |
| **Maintenance** | None: n8n handles updates, backups and security. | You update n8n, secure the editor login, keep the encryption key and back up the database. |
| **Reliability** | Managed and always on. | Depends on the instance; a 512 MB instance can run out of memory with an AI agent. |
| **Setup time** | About 30 minutes (this guide). | A few hours, plus ongoing care. |

**Recommendation:** use the n8n Cloud trial for the mock interview and presentation.
Pay for Starter only if you want the demo to stay live afterwards. At the default limits,
the site sends at most 60 messages a day, about 1,800 a month, which fits Starter's
2,500 executions. The portfolio works fully without any of this, in demonstration mode.
