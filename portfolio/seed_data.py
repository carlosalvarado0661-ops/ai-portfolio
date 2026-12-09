"""
Starting content for the portfolio, loaded by `python manage.py seed_portfolio`.

Rules followed here:
  * Facts come only from the course code itself (../langchain_project_1, ../ml,
    ../n8n and the exported workflows in n8n_workflows/) or from information Carlos
    provided. Nothing is invented.
  * Everything else is a "[Placeholder: ...]" prompt. The site shows these greyed
    out, and the project is flagged needs_review until Carlos rewrites them in the admin.
"""

# --- Reusable placeholder prompts -----------------------------------------------

P_BUSINESS_PROBLEM = (
    '[Placeholder: Describe the business problem this project addresses: who has the problem, '
    'what it costs them today, and why it matters.]'
)
P_SOLUTION = '[Placeholder: Explain how the solution works, from input to output, in three or four sentences.]'
P_TOOLS = '[Placeholder: List each tool on its own line, optionally as "Tool — what you used it for".]'
P_FEATURES = '[Placeholder: List the main features, one per line.]'
P_CONTRIBUTION = '[Placeholder: Describe what you personally built, decided, or delivered on this project.]'
P_CHALLENGE = '[Placeholder: Describe the hardest problem you ran into and how you solved it.]'
P_LESSONS = (
    '[Placeholder: Describe what you learned, technically and professionally, and what you would '
    'do differently next time.]'
)
P_VALUE = (
    '[Placeholder: Explain the value for a business: time saved, better decisions, lower cost, or a '
    'new capability. Only use numbers you can support.]'
)


def _placeholders(**overrides):
    """All case-study fields as placeholders, except the ones given."""
    fields = {
        'business_problem': P_BUSINESS_PROBLEM,
        'solution_overview': P_SOLUTION,
        'tools_used': P_TOOLS,
        'key_features': P_FEATURES,
        'contribution': P_CONTRIBUTION,
        'challenge': P_CHALLENGE,
        'lessons_learned': P_LESSONS,
        'business_value': P_VALUE,
    }
    fields.update(overrides)
    return fields


# --- The six required course projects -------------------------------------------

COURSE_PROJECTS = [
    {
        'slug': 'ai-chatbot',
        'title': 'AI Chatbot',
        'summary': 'A conversational AI chatbot built for my AI coursework.',
        'category': 'ai',
        'placeholder_icon': 'chat',
        'tech_tags': 'AI, Chatbot',
        'is_featured': True,
        'display_order': 10,
        **_placeholders(),
    },
    {
        # The required "n8n Agent Workflow" project is the Job Search Agent
        # (source: n8n_workflows/Job Search.json, published as workflows/job-search-agent.json).
        'slug': 'n8n-agent-workflow',
        'title': 'n8n Job Search Agent',
        'summary': (
            'An AI career-search agent built in n8n: a student describes their major, interests and '
            'preferred location in a chat, and the agent searches live US job listings through the Adzuna API.'
        ),
        'description': (
            'The n8n Agent Workflow project for my AI course. A student chats with an AI agent, which turns '
            'the conversation into searches of current US job listings, returns the matches in a fixed '
            'format, and saves each listing to a Google Sheet.'
        ),
        'category': 'automation',
        'placeholder_icon': 'workflow',
        'tech_tags': 'n8n, AI Agents, OpenAI, Adzuna API, Google Sheets',
        'is_featured': True,
        'display_order': 20,
        **_placeholders(
            business_problem=(
                'College students looking for internships and entry-level jobs have to translate their major '
                'and interests into search keywords, search again when nothing comes back, and keep track of '
                'promising listings on their own.\n\n'
                'This workflow hands that loop to an AI agent: the student describes what they want in plain '
                'language, and the agent decides what to search for, broadens the search when needed, and '
                'keeps a running list of results.'
            ),
            solution_overview=(
                "A chat message starts the workflow. An n8n AI Agent running OpenAI's gpt-4o-mini first makes "
                "sure it knows the student's major, interests and location, and asks for anything missing. It "
                "then calls an HTTP Request tool connected to Adzuna's US job search API. The first search "
                'requires all of the main keywords; if nothing comes back, the agent broadens it with '
                '"any of these words" terms, and it uses an exact-phrase search only when the student names a '
                'specific job title. It makes at most two searches, and a Simple Memory node keeps the recent '
                'conversation so the student can refine the request.\n\n'
                'A Structured Output Parser forces the answer into a fixed JSON shape: a short reply for the '
                'chat, plus a list of jobs with ID, title, company, location, salary range, link, posting date '
                'and description. The reply goes back to the chat, while a Code node splits the job list into '
                'one item per listing and a Google Sheets node appends each one to a results spreadsheet, '
                'updating rows that already exist (matched on Job ID) so repeated searches do not create '
                'duplicates.'
            ),
            tools_used=(
                'n8n 2.35.7 — visual workflow and AI agent builder\n'
                'Docker Compose — runs n8n locally in a container, with a named volume that keeps '
                'workflows between restarts\n'
                'n8n AI Agent — the conversational agent that decides when and how to search\n'
                'OpenAI gpt-4o-mini — the language model behind the agent\n'
                'Simple Memory — keeps the recent conversation for follow-up questions\n'
                'Adzuna Jobs API — live US job listings, called through an HTTP Request tool\n'
                'Structured Output Parser — returns the reply and the job list as predictable JSON\n'
                'JavaScript Code node — splits the job list into one item per listing\n'
                'Google Sheets — stores every listing, matched on Job ID to avoid duplicates'
            ),
            key_features=(
                'Chat interface: students describe themselves in plain language\n'
                'Asks for the major, interests and location before searching, if any is missing\n'
                'Search strategy: all keywords first, a broader "any of these words" search if nothing is found, '
                'exact-phrase search only on request\n'
                'At most two searches per request, and only listings the API actually returned\n'
                'Structured results: title, company, location, salary range, link, posting date and description\n'
                'Results saved to Google Sheets with no duplicates, thanks to Job ID matching'
            ),
            business_value=(
                'Turns a multi-step job search into one conversation, using live listings from a job API '
                "instead of the model's general knowledge.\n\n"
                'The agent reports only listings the API returned, each with a link, so every result can be '
                'checked and followed up.\n\n'
                'Every listing lands in a Google Sheet without duplicates, which gives the student a ready-made '
                'tracking list.'
            ),
        ),
    },
    {
        'slug': 'langchain-agent',
        'title': 'LangChain Agent',
        'summary': (
            "A conversational assistant built with LangChain's agent framework and an OpenAI chat model, "
            "running as a command-line chat that keeps the conversation's context."
        ),
        'category': 'ai',
        'placeholder_icon': 'workflow',
        'tech_tags': 'Python, LangChain',
        'is_featured': True,
        'display_order': 30,
        **_placeholders(
            solution_overview=(
                "A Python script creates a LangChain agent around OpenAI's gpt-4.1-mini chat model, with "
                'temperature set to 0 for consistent answers and a system prompt that tells the assistant '
                'to understand the user\'s intent and respond directly and professionally.\n\n'
                'A command-line loop reads each message, sends it to the agent together with the earlier '
                'conversation, prints the reply, and adds both turns to the chat history, so follow-up '
                'questions keep their context. Typing "bye" or "exit" ends the session. The OpenAI API key '
                'is loaded from a .env file instead of being written into the code.'
            ),
            tools_used=(
                'Python — the chat loop and application logic\n'
                'LangChain — create_agent builds the agent around the chat model\n'
                "langchain-openai — ChatOpenAI connects LangChain to OpenAI's gpt-4.1-mini\n"
                'OpenAI API — the language model behind the replies\n'
                'python-dotenv — loads the API key from a .env file\n'
                'OpenAI Python SDK — a helper script lists the models available to the API key'
            ),
            key_features=(
                'Interactive command-line chat that runs until the user types "bye" or "exit"\n'
                'Conversation memory: each request includes the earlier messages, so follow-up questions keep their context\n'
                'System prompt that keeps answers direct and professional\n'
                'Temperature 0 for consistent, repeatable answers\n'
                'API key kept out of the source code in a .env file\n'
                'Built in two steps: a single-prompt test, then the interactive chat'
            ),
        ),
    },
    {
        'slug': 'ai-studio-media',
        'title': 'AI Studio Media',
        'summary': 'A generative media project created with Google AI Studio.',
        'category': 'ai',
        'eyebrow': 'Generative AI',
        'placeholder_icon': 'media',
        'tech_tags': 'Google AI Studio',
        'display_order': 40,
        **_placeholders(),
    },
    {
        'slug': 'machine-learning',
        'title': 'Machine Learning',
        'summary': (
            'A scikit-learn classification project that trains k-nearest neighbors models on the Iris '
            'flower and handwritten Digits datasets and checks their predictions against test data.'
        ),
        'category': 'machine-learning',
        'eyebrow': 'Data Analytics',
        'placeholder_icon': 'chart',
        'tech_tags': 'Python, scikit-learn',
        'display_order': 50,
        **_placeholders(
            solution_overview=(
                'Two Python scripts follow the standard supervised-learning workflow. Each loads a dataset '
                'that ships with scikit-learn (150 Iris flowers measured across three species, and 8×8 '
                'images of handwritten digits), splits it into training and test sets with '
                'train_test_split, fits a KNeighborsClassifier, and predicts the test set.\n\n'
                'The scripts then compare predicted and expected labels, list every misclassified example, '
                'and report the accuracy score. The Digits script also uses matplotlib to display a grid of '
                'sample digit images with their labels.'
            ),
            tools_used=(
                'Python — scripts for each experiment\n'
                'scikit-learn — built-in datasets, train_test_split, KNeighborsClassifier and accuracy scoring\n'
                'matplotlib — grid of sample digit images\n'
                'NumPy — the arrays that hold the features and labels'
            ),
            key_features=(
                'Classifies Iris flowers into three species from four measurements\n'
                'Recognizes handwritten digits (0–9) from 8×8 pixel images\n'
                'Train/test split, so each model is evaluated on data it has not seen\n'
                'Predicted and expected labels compared side by side, using species names\n'
                'List of every misclassified example for error analysis\n'
                'Accuracy reported as a percentage\n'
                'Grid of sample digit images with their labels (matplotlib)'
            ),
        ),
    },
    {
        'slug': 'campus-skillswap',
        'title': 'Campus SkillSwap',
        'summary': 'Campus SkillSwap, a Django web application built during my AI coursework.',
        'category': 'web-development',
        'placeholder_icon': 'web',
        'tech_tags': 'Django, SQL',
        'display_order': 60,
        **_placeholders(),
    },
]


# --- Other course projects: published, listed after the six required ones ---------

ADDITIONAL_COURSE_PROJECTS = [
    {
        # The AI course midterm (source: n8n_workflows/MidTerm2.json, published as
        # workflows/ace-handy-man-services.json). Every fact below comes from that file.
        'slug': 'ace-handy-man-services',
        'title': 'ACE Handy Man Multi-Agent Workflow',
        'summary': (
            'A multi-agent n8n workflow that turns a handyman service request into a priced estimate with '
            'three proposed appointment times, and flags unclear requests for human review.'
        ),
        'description': (
            'The midterm project for my AI course, built around the ACE Handy Man Services scenario. Four AI '
            'agents split the work of handling a customer request: intake, pricing, scheduling and the '
            'customer email.'
        ),
        'category': 'automation',
        'eyebrow': 'Multi-agent automation',
        'placeholder_icon': 'workflow',
        'tech_tags': 'n8n, Multi-Agent AI, OpenAI, Google Sheets, Gmail',
        'display_order': 70,
        **_placeholders(
            business_problem=(
                'A handyman business receives service requests as free text: customers describe the problem '
                'in their own words, give a preferred date and time, and choose how urgent it is.\n\n'
                'For every request, someone has to work out which service it needs, look up the base price, '
                'the travel fee for the customer\'s ZIP code and the urgency fee, suggest appointment times, '
                'and write back to the customer. Requests that are unclear or outside the service catalog '
                'need a person\'s attention instead of an automatic quote.'
            ),
            solution_overview=(
                'A new row in the customer-responses sheet starts the workflow (the Google Sheets trigger checks '
                'every minute). Four AI agents, each with its own gpt-4o-mini model and structured output '
                'parser, handle one step each:\n\n'
                '1. Intake Agent: reads the request, looks up the active services in the Service_Prices sheet, '
                "and returns the customer's details, the matched service, the requested date and time, an "
                'urgency level and a status. Requests that need clarification go to an email alert instead of '
                'pricing.\n'
                '2. Pricing Agent: looks up the base price (Service_Prices), the travel fee for the customer\'s '
                'ZIP code, with a DEFAULT row as fallback (Travel_Fees), and the urgency fee (Urgency_Fees). A '
                'Code node, not the AI, adds the three amounts into the total quote after checking that each '
                'one is a valid number.\n'
                '3. Scheduling Agent: proposes three appointment times in the America/Chicago time zone that '
                'respect the urgency window (High within 24 hours, Medium within 48 hours, Low within 3–4 days) '
                'and never fall in the past. Requests it cannot schedule go to a review email.\n'
                '4. Communications Agent: writes the customer email with the itemized estimate and the three '
                'proposed times, stated clearly as proposals, and a Gmail node sends it. In the current version '
                "all three Gmail nodes send to the workflow owner's address."
            ),
            tools_used=(
                'n8n — visual workflow and multi-agent builder\n'
                'n8n AI Agent nodes (4) — intake, pricing, scheduling and communications\n'
                'OpenAI gpt-4o-mini — the language model behind each agent\n'
                'Structured Output Parsers (4) — one JSON schema per agent\n'
                'Google Sheets — request intake (trigger) plus the service, travel-fee and urgency-fee tables, '
                'used as agent tools\n'
                'JavaScript Code node — calculates the total quote outside the AI\n'
                'If nodes (2) — route requests that need clarification or review\n'
                'Gmail — clarification alerts, scheduling-review alerts and the estimate email'
            ),
            key_features=(
                'Four specialized AI agents, each with one job and its own output schema\n'
                'Matches free-text descriptions to the active service catalog by meaning, not exact wording\n'
                'Prices come only from Google Sheets: the agents are told never to invent services or prices\n'
                'Total quote calculated by code, with checks for missing or invalid amounts\n'
                'Three proposed appointment times that respect urgency windows and never fall in the past\n'
                'Human in the loop: unclear requests and scheduling problems trigger email alerts instead of an estimate\n'
                'Customer email with an itemized estimate, clearly marked as proposals and not a confirmed booking'
            ),
            business_value=(
                "Each request gets a consistent, itemized estimate built only from the business's own price "
                'sheets.\n\n'
                'Prices, fees and the service catalog can be changed in Google Sheets without touching the '
                'workflow.\n\n'
                'Unclear or unusual requests go to a person by email instead of producing a wrong quote, and '
                'customers get three appointment options that match how urgent their request is.'
            ),
        ),
    },
    {
        # Source: ../Learning Log Project(True) (read only, never modified) and its live site.
        'slug': 'learning-log',
        'title': 'Learning Log',
        'summary': (
            'A Django web app where each user keeps a private log of the topics they are learning, with '
            'dated notes for each topic. It is live on Render.'
        ),
        'description': (
            'A full Django application with user accounts, deployed to Render. It later became the starting '
            'point for GIGO Sports and for this portfolio site.'
        ),
        'category': 'web-development',
        'eyebrow': 'Django web application',
        'placeholder_icon': 'web',
        'tech_tags': 'Python, Django, Bootstrap, Render',
        'demo_url': 'https://learning-log-6lwh.onrender.com/',
        'display_order': 80,
        **_placeholders(
            business_problem=(
                'People learning several subjects at once need one place to record what they learn, organized '
                'by topic, that only they can see.'
            ),
            solution_overview=(
                'The project has two Django apps. MainApp stores the learning log: each Topic belongs to the '
                'user who created it, and each Entry belongs to a topic and is dated automatically. Pages list '
                "the user's topics, show a topic's entries newest first, and add topics and add or edit "
                'entries. Every one of them requires login, and a user who opens someone else\'s topic gets a '
                '404 page.\n\n'
                "The users app handles sign-up with Django's UserCreationForm, logs the new user in straight "
                "away, and uses Django's built-in login and logout views. Pages are styled with Bootstrap 4 "
                'through django-bootstrap4. On Render, a start script runs the database migrations and then '
                'starts Gunicorn.'
            ),
            tools_used=(
                'Python and Django 6.1 — models, views, forms, authentication and templates\n'
                'SQLite — database\n'
                'Bootstrap 4 (django-bootstrap4) — responsive layout and navigation bar\n'
                'Gunicorn — web server on Render\n'
                'Render — hosts the live site\n'
                'Git and GitHub — version control and the source Render deploys from'
            ),
            key_features=(
                "Sign up, log in and log out with Django's authentication\n"
                'Create topics, add dated entries and edit them\n'
                'Entries listed newest first under each topic\n'
                "Each user sees only their own topics; another user's topic returns a 404 page\n"
                'Login required on every page that shows or changes data\n'
                'Responsive navigation bar that greets the logged-in user\n'
                'Live on Render'
            ),
            business_value=(
                'It covers the core of most business web apps: user accounts, data that belongs to each user, '
                'and protection against people viewing each other\'s data. The same foundation was reused for '
                'GIGO Sports and for this portfolio.'
            ),
            contribution=(
                'I built the whole app: the Topic and Entry models, the URLs, views and forms, the Bootstrap '
                "templates, user registration and login, and the checks that keep each user's topics private. "
                'I put the code on GitHub and deployed it to Render myself.'
            ),
            challenge=(
                'Getting it to run online. The app worked on my Windows laptop but not on Render.\n\n'
                'First, Django refused the requests because the Render domain was missing from ALLOWED_HOSTS, '
                'and my first fix had a one-character typo in the domain name. Second, pages could not find '
                'their templates: Windows treats a "mainapp" and a "MainApp" folder as the same, but Render\'s '
                'Linux servers do not. Correcting the domain and renaming the folder to match the app fixed both.'
            ),
            lessons_learned=(
                'How the pieces of a Django project fit together: models, URLs, views, templates and forms.\n\n'
                'How to keep data private with a login requirement and an owner check on every page, not just '
                'by hiding links.\n\n'
                'Working on my laptop is not the same as working in production. Host settings, the capital '
                'letters in file names and what goes into git all need checking when deploying.\n\n'
                'A solid foundation is reusable: this project became the starting point for GIGO Sports and '
                'this portfolio.'
            ),
        ),
    },
]


# --- n8n workflows shown on project pages (see models.WorkflowShowcase) -----------
# Keyed by the project's seed slug. The files are sanitized copies made with
# `python manage.py sanitize_workflow`; the originals stay in n8n_workflows/ (git-ignored).

WORKFLOW_SHOWCASES = {
    'n8n-agent-workflow': {
        'workflow_file': 'job-search-agent.json',
        'live_demo': 'job_search',
        'allow_download': True,
        'architecture': (
            'Ten nodes in three parts.\n\n'
            'Conversation: "When chat message received" starts the AI Agent. Four sub-nodes plug into the '
            'agent: the OpenAI Chat Model (gpt-4o-mini), Simple Memory, the HTTP Request tool that searches '
            'Adzuna, and a Structured Output Parser.\n\n'
            "Chat reply: Edit Fields takes the reply text from the agent's structured answer and returns it "
            'to the chat.\n\n'
            'Record keeping: a Code node turns the jobs array into one item per listing, and "Append or update '
            'row in sheet" writes each one to Google Sheets, using Job ID as the matching column. Both '
            'branches end in a No Operation node.'
        ),
        'technical_explanation': (
            "The agent is n8n's AI Agent node (up to 10 reasoning steps) on OpenAI's gpt-4o-mini. Its only "
            "tool is an HTTP Request node pointed at Adzuna's US search endpoint "
            '(api.adzuna.com/v1/api/jobs/us/search/1). The model fills in four query parameters itself (what, '
            "where, what_or and what_phrase) through n8n's $fromAI() expressions, guided by the tool "
            'description; results_per_page is fixed at 10. The Adzuna app ID and key live in an n8n '
            'credential, not in the workflow.\n\n'
            'The system prompt sets the search strategy: required keywords first (what), a broader "any of '
            'these words" search (what_or) only when the first search finds nothing, an exact phrase '
            '(what_phrase) only for a specific title, and at most two searches. It also tells the agent '
            'which fields of each Adzuna result to use and never to invent listings.\n\n'
            'A Structured Output Parser makes the answer predictable: a reply plus a jobs array with id, '
            'title, company, location, link, salary_min, salary_max, posted and description. Because the '
            'answer is structured, ordinary nodes can use it: Edit Fields returns the reply to the chat, and '
            'a JavaScript Code node turns the jobs into separate items for Google Sheets, which uses "Append '
            'or Update" with Job ID as the matching column.\n\n'
            'The live demo on this page runs a separate copy of the workflow: a Webhook trigger protected by '
            'a secret header replaces the chat trigger, a Respond to Webhook node returns the structured '
            'answer, and the Google Sheets branch is removed, so visitors never write to a spreadsheet. The '
            "portfolio's server calls that webhook, so its address and secret are never sent to the browser."
        ),
    },
    'ace-handy-man-services': {
        'workflow_file': 'ace-handy-man-services.json',
        'live_demo': '',
        'allow_download': True,
        'architecture': (
            '23 nodes. The main path runs left to right: Google Sheets Trigger → Intake Agent → Needs '
            'Clarification? → Pricing Agent → Calculate Total Quote → Scheduling Agent → Scheduling Needs '
            'Review? → Communications Agent → Send Customer Estimate.\n\n'
            'Two branches leave the main path: "Needs Clarification?" sends unclear requests to the '
            'Clarification Alert email, and "Scheduling Needs Review?" sends scheduling problems to the '
            'Scheduling Review Alert email.\n\n'
            'Each agent has its own sub-nodes: an OpenAI Chat Model and a Structured Output Parser for all '
            'four. The Intake Agent also uses the Get_Active_Services sheet tool, and the Pricing Agent uses '
            'Get_Service_Price, Get_Travel_Fee and Get_Urgency_Fee.'
        ),
        'technical_explanation': (
            'Every agent is an n8n AI Agent node on gpt-4o-mini with its own Structured Output Parser, so each '
            'step hands the next one a fixed JSON object rather than free text. A status field moves the '
            'request along: the Intake Agent returns ready, needs_clarification or needs_review; the Pricing '
            'Agent returns ready_for_calculation or needs_review; the Code node marks a valid quote as priced; '
            'and the Scheduling Agent returns ready_for_communication or needs_clarification. The two If nodes '
            'route on these values.\n\n'
            'The Google Sheets tools are how the agents look things up. Get_Active_Services reads the '
            'Service_Prices sheet filtered to Active = Yes. Get_Service_Price filters the same sheet by Service '
            "ID, with the ID chosen by the model through n8n's $fromAI(). Get_Travel_Fee and Get_Urgency_Fee "
            'read the Travel_Fees and Urgency_Fees sheets; the prompt tells the agent to use the DEFAULT travel '
            'row when no ZIP code matches.\n\n'
            'Arithmetic is kept out of the language model. The Pricing Agent only retrieves the three '
            'amounts. The Calculate Total Quote Code node checks that each one is a finite, non-negative '
            'number and adds them, or marks the request needs_review with no total.\n\n'
            "The prompts also guard against bad input. The Intake Agent copies the customer's description "
            'exactly instead of rewriting it, treats customer text and catalog content as data rather than '
            'instructions, and never invents services, IDs or prices. The Scheduling Agent receives the '
            "current date and time in America/Chicago (from n8n's $now), so it never proposes a time in the past."
        ),
    },
}


# --- Cover images -----------------------------------------------------------------
# Screenshots of each project's own live site, taken 2026-12-08 (portfolio/seed_media/covers/).
# A project gets its cover only while it has neither a cover image nor alt text, so
# replacing or clearing it in the admin is never undone.

COVER_IMAGES = {
    'gigo-sports': (
        'gigo-sports.png',
        'The GIGO Sports live site: pickleball events open for registration, grouped by date, each showing '
        'the spots left and a Join button.',
    ),
    'learning-log': (
        'learning-log.png',
        'The Learning Log live site home page: "Track your learning." with a Register button.',
    ),
}


# --- Earlier seeded values ----------------------------------------------------------
# `seed_portfolio` replaces a field with its new seed text only while the field still
# holds exactly what an earlier version of this file put there, or a standard
# placeholder. Anything Carlos has written himself is never touched.

PREVIOUS_SEED_VALUES = {
    'gigo-sports': {
        'summary': (
            'A Django web app for running pickleball multiweek leagues and tournaments, with tools for '
            'directors, players, and spectators.'
        ),
        'description': '',
        'eyebrow': '',
        'tech_tags': 'Python, Django',
        'github_url': '',
        'demo_url': '',
        'business_problem': (
            'A pickleball director wants to decide exactly how much play happens each week within the '
            'courts and hours available. Players need to find an event, join quickly from their phones, '
            'see where to play, and follow the standings.'
        ),
        'tools_used': (
            'Python and Django — models, views, forms, authentication and server-rendered templates\n'
            'SQLite — local database\n'
            'PostgreSQL — database for the Render deployment\n'
            + P_TOOLS
        ),
        'key_features': (
            'Directors: a weekly planner and an organizer dashboard\n'
            'Players: a phone-first Join flow and a "my next match" view\n'
            'Spectators: live scores and standings\n'
            'Supports both multiweek leagues and tournaments'
        ),
        'contribution': (
            '[Placeholder: Describe your role: who the client is (no names needed), what you decided and '
            'built yourself, and how you worked with her on the requirements.]'
        ),
        'challenge': (
            '[Placeholder: Describe the hardest problem, for example fitting a week of matches into the '
            'available courts and hours without double-booking anyone, and how you solved it.]'
        ),
    },
    'n8n-agent-workflow': {
        'title': 'n8n Agent Workflow',
        'summary': 'An AI agent workflow built in n8n, a visual automation platform, self-hosted with Docker.',
        'description': '',
        'tech_tags': 'n8n, Agents',
        'tools_used': (
            'n8n 2.35.7 — visual workflow and AI agent builder\n'
            'Docker Compose — runs n8n locally in a container, with a named volume that keeps '
            'workflows between restarts\n'
            '[Placeholder: Add the AI model, APIs, and other services the workflow connects to, one per line.]'
        ),
    },
}

STANDARD_PLACEHOLDERS = {
    P_BUSINESS_PROBLEM, P_SOLUTION, P_TOOLS, P_FEATURES, P_CONTRIBUTION, P_CHALLENGE, P_LESSONS, P_VALUE,
}


# --- Professional and independent projects: unpublished drafts -------------------
# Only what Carlos stated (name, organization, stack) or what the project's own
# README says. They stay hidden from visitors until he completes and publishes them.

DRAFT_PROJECTS = [
    {
        'slug': 'rfid-attendance-system',
        'title': 'RFID Attendance System',
        'summary': 'An RFID-based attendance system developed at Fundación Kinal.',
        'category': 'automation',
        'eyebrow': 'Fundación Kinal',
        'project_type': 'professional',
        'placeholder_icon': 'workflow',
        'tech_tags': 'RFID',
        'display_order': 110,
        **_placeholders(),
    },
    {
        'slug': 'ai-meeting-intelligence',
        'title': 'AI Meeting Intelligence',
        'summary': 'An AI meeting-intelligence application built with FastAPI, Ollama, and Docker at Fundación Kinal.',
        'category': 'ai',
        'eyebrow': 'Fundación Kinal',
        'project_type': 'professional',
        'placeholder_icon': 'chat',
        'tech_tags': 'FastAPI, Ollama, Docker',
        'display_order': 120,
        **_placeholders(tools_used='FastAPI\nOllama\nDocker\n' + P_TOOLS),
    },
    {
        'slug': 'library-management-system',
        'title': 'Library Management System',
        'summary': 'A library management system built as microservices with REST APIs at Fundación Kinal.',
        'category': 'web-development',
        'eyebrow': 'Fundación Kinal',
        'project_type': 'professional',
        'placeholder_icon': 'web',
        'tech_tags': 'Microservices, REST APIs',
        'display_order': 130,
        **_placeholders(),
    },
]


# --- Independent projects: published ---------------------------------------------
# Carlos asked for these to be listed. Facts come from each project's own README,
# brief, code and git history (../PickleballApp).

GIGO_CONTRIBUTION = (
    "I turned a pickleball director's needs into a detailed product brief: the playing formats, the weekly "
    'planner rules, event roles, and a set of acceptance tests the app had to pass. I then built the app in '
    'milestones with Claude as my AI coding partner, tested each milestone against those scenarios, made the '
    'product decisions, and deployed it to Render with PostgreSQL.'
)

GIGO_CHALLENGE = (
    'Building a schedule the director could trust. Each week has to fit the requested matches into a fixed '
    'number of courts and hours without double-booking a court, team or player, including players entered in '
    'two divisions, and some requests simply do not fit.\n\n'
    'I kept the scheduling rules in a separate, tested Python package, and the generator reports every match '
    'it cannot place as Unscheduled, with the reason and a concrete fix, instead of dropping it. Changing a week '
    'after it was published was the second hard part: changes now go through a preview that the director '
    'publishes or discards, and results already played are never touched.'
)

INDEPENDENT_PROJECTS = [
    {
        'slug': 'gigo-sports',
        'title': 'GIGO Sports',
        'summary': (
            'A Django web app for running pickleball multiweek leagues and tournaments: a weekly league '
            'planner for directors, a phone-first Join flow for players, and live scores and standings '
            'for spectators.'
        ),
        'description': (
            'Built for a pickleball director who runs tournaments and multiweek leagues. It started as a copy '
            'of my Learning Log project, grew to serve multiple clubs, and is live on Render.'
        ),
        'category': 'web-development',
        'eyebrow': 'Sports league web app',
        'project_type': 'independent',
        'placeholder_icon': 'web',
        'tech_tags': 'Python, Django, PostgreSQL, JavaScript, Render',
        'github_url': 'https://github.com/carlosalvarado0661-ops/gigo-sports',
        'demo_url': 'https://gigo-sports.onrender.com/',
        'display_order': 140,
        **_placeholders(
            business_problem=(
                'A pickleball director wants to decide exactly how much play happens each week within the '
                'courts and hours available. Players need to find an event, join quickly from their phones, '
                'see where to play, and follow the standings.\n\n'
                'The director also needs help on event day: co-admins and scorekeepers who can manage only '
                'the events they are given, standings that stay correct when a score is fixed, and a way to '
                'handle substitutions and withdrawals without losing results already played.'
            ),
            solution_overview=(
                'A Django web app with server-rendered pages, responsive CSS and light JavaScript. The scheduling '
                'and standings logic lives in a separate plain-Python package (competition) with no Django code '
                'in it, so a future mobile app could reuse the same rules.\n\n'
                'The heart of the app is the weekly league planner. The director creates a week or copies the '
                'last one, then sets targets for each division: matches per team, total matches, or both. An '
                'analysis box explains what the numbers imply as she types, for example "6 teams × 2 each ÷ 2 = '
                '6 matches", and points out conflicts. Generating a draft builds a schedule that never '
                'double-books a court, team or player, including players entered in two divisions, and respects '
                'rest time. Matches that cannot fit are kept as Unscheduled with a concrete suggestion, such as '
                'extending the end time or using another court. Weeks are published one at a time after a '
                'publish check.\n\n'
                'Players see what is live now, what is open for registration and their own events, and join in '
                'two taps (Join, then Confirm). Join codes, invitation links, QR codes and text-message links '
                'open an event directly. The same code runs locally on SQLite and on Render with PostgreSQL.'
            ),
            tools_used=(
                'Python and Django — models, views, forms, email login and server-rendered templates\n'
                'Plain-Python competition package — match targets, pairing, court scheduling, partner rotation, '
                'standings and playoffs\n'
                'HTML, CSS and JavaScript — responsive, phone-first pages and live planner previews\n'
                'SQLite — local development database\n'
                'PostgreSQL — database on the live site\n'
                'Render — hosting, set up with a Blueprint (render.yaml)\n'
                'Gunicorn and WhiteNoise — web server and static files on the live site\n'
                'segno — QR codes for event invitations\n'
                'Pillow — player profile photos\n'
                'Git and GitHub — version control'
            ),
            key_features=(
                'Weekly league planner: set matches per team or total matches and see what they imply, and any '
                'conflicts, as you type\n'
                'Schedule generator that never double-books a court, team or player and respects rest time\n'
                'Matches that cannot fit are kept as Unscheduled with a suggested fix, never silently dropped\n'
                'Copy last week, edit the copy, and publish one week at a time after a publish check\n'
                'Fixed-partner doubles and scramble formats, with full partner rotation for scrambles\n'
                'Round robin plus a single-elimination playoff seeded from the standings\n'
                'Event-specific roles (organizer, co-admin, scorekeeper, player, spectator) enforced on the server\n'
                'Two-tap Join flow with join codes, invitation links, QR codes and text-message links\n'
                '"My next match" view with the time, court, partner and opponents\n'
                'Court-by-court event-day view with quick score entry\n'
                'Configurable standings and tie-break rules\n'
                'Private events that open only with a join code\n'
                'Can be installed on a phone as a web app'
            ),
            business_value=(
                'The director decides exactly how much play happens each week within her courts and hours, and '
                'sees why a request does not fit before anything is published. Players can find and join an '
                'event from their phones and see where to play, and the director can run an entire event from '
                'the app instead of the Django admin.'
            ),
            contribution=GIGO_CONTRIBUTION,
            challenge=GIGO_CHALLENGE,
            lessons_learned=(
                'Clear requirements save time. Defining terms such as meeting, match and round, and writing the '
                'acceptance tests first, made both the build and the client conversations easier.\n\n'
                'Business rules belong outside the web pages, where they can be tested on their own and reused '
                'later, for example by a mobile app.\n\n'
                'A tool earns trust by explaining itself: when a request does not fit, show why and suggest a fix '
                'instead of quietly changing it.\n\n'
                'Measure before making promises. The client\'s "500 users" had to be defined and load-tested, '
                'and the limits written down.'
            ),
        ),
    },
]


# --- Profile --------------------------------------------------------------------
# Identity fields already have these values as model defaults; the rest start blank
# and are filled only while every one of them is still blank (see seed_portfolio).

PROFILE_IDENTITY_FIELDS = {'full_name', 'headline', 'university', 'location', 'class_label', 'tagline'}

PROFILE = {
    'full_name': 'Carlos Alvarado',
    'headline': 'Finance & Management Information Systems',
    'university': 'Baylor University',
    'location': 'Waco, Texas',
    'class_label': 'Class of 2027',
    'tagline': (
        'Bridging the gap between business and technology through artificial intelligence, '
        'data analytics, and software development.'
    ),
    'short_bio': (
        '[Placeholder: Two or three sentences introducing yourself: what you study, what you build, '
        'and what you want to do next.]'
    ),
    'about_intro': (
        '[Placeholder: Your personal introduction: your background, what drew you to finance and '
        'technology, and what you are working toward.]'
    ),
    'career_interests': (
        'AI implementation, business technology, finance, software development, and data analytics.'
    ),
    'entrepreneurial_interests': (
        '[Placeholder: Describe your interest in entrepreneurship: ventures you have started or want '
        'to build, and why.]'
    ),
    'approach': (
        '[Placeholder: Describe how you approach a business problem, from understanding the process '
        'and the people to choosing the technology.]'
    ),
    'github_url': 'https://github.com/carlosalvarado0661-ops',
}


# --- Skills (suggested; Carlos reviews them in the admin) -------------------------

SKILL_CATEGORIES = [
    {
        'name': 'Artificial Intelligence',
        'slug': 'artificial-intelligence',
        'icon': 'cpu',
        'description': 'AI agents, language-model applications, and machine learning.',
        'skills': [
            ('AI agents', ['n8n-agent-workflow', 'langchain-agent', 'ace-handy-man-services']),
            ('LangChain', ['langchain-agent']),
            ('n8n', ['n8n-agent-workflow', 'ace-handy-man-services']),
            ('Google AI Studio', ['ai-studio-media']),
            ('Machine learning', ['machine-learning']),
        ],
    },
    {
        'name': 'Software Development',
        'slug': 'software-development',
        'icon': 'code-slash',
        'description': 'Web applications, APIs, and the tools used to build and ship them.',
        'skills': [
            ('Python', ['langchain-agent', 'machine-learning', 'gigo-sports', 'learning-log']),
            ('Django', ['campus-skillswap', 'gigo-sports', 'learning-log']),
            ('SQL', ['campus-skillswap']),
            ('HTML and CSS', ['gigo-sports', 'learning-log']),
            ('JavaScript', ['n8n-agent-workflow', 'ace-handy-man-services', 'gigo-sports']),
            ('REST APIs', ['n8n-agent-workflow']),
            ('Git and GitHub', ['gigo-sports', 'learning-log']),
        ],
    },
    {
        'name': 'Data Analytics',
        'slug': 'data-analytics',
        'icon': 'bar-chart-line',
        'description': 'Turning data into models, visuals, and decisions.',
        'skills': [
            ('R', []),
            ('scikit-learn', ['machine-learning']),
            ('Excel', []),
            ('Data visualization', ['machine-learning']),
            ('Business intelligence', []),
        ],
    },
    {
        'name': 'Finance and Business',
        'slug': 'finance-and-business',
        'icon': 'briefcase',
        'description': 'Financial analysis and the business processes technology should serve.',
        'skills': [
            ('Financial modeling', []),
            ('Financial analysis', []),
            ('Valuation', []),
            ('Business process analysis', []),
            ('Operations and logistics', []),
        ],
    },
]


# --- Timeline -------------------------------------------------------------------
# Only Baylor is published. The other organizations are drafts holding just the
# organization name until Carlos adds his role, dates and responsibilities.

P_EXPERIENCE = '[Placeholder: Your role, dates, and two to four bullet points about what you did, one per line.]'

EXPERIENCE = [
    {
        'kind': 'education',
        'organization': 'Baylor University',
        'title': 'Finance & Management Information Systems',
        'location': 'Waco, Texas',
        'date_label': 'Expected May 2027',
        'order': 1,
        'is_published': True,
    },
    {'kind': 'work', 'organization': 'Kumho Tire Mexico', 'description': P_EXPERIENCE, 'order': 10, 'is_published': False},
    {'kind': 'work', 'organization': 'Fundación Kinal', 'description': P_EXPERIENCE, 'order': 20, 'is_published': False},
    {
        'kind': 'work',
        'organization': 'MIZPA S.A. / Vital Car Service',
        'description': P_EXPERIENCE,
        'order': 30,
        'is_published': False,
    },
]
