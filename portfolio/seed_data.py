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


# --- The five required course projects ------------------------------------------
# The instructor's list for Django Project III, in his order. The chatbot on that list is
# not a project page: it is a Chatbase assistant that answers questions about Carlos.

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

COURSE_PROJECTS = [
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
            'The n8n Agent Workflow project and midterm for my AI course, built around the ACE Handy Man '
            'Services scenario. Four AI '
            'agents split the work of handling a customer request: intake, pricing, scheduling and the '
            'customer email.'
        ),
        'category': 'automation',
        'eyebrow': 'Multi-agent automation',
        'placeholder_icon': 'workflow',
        'tech_tags': 'n8n, Multi-Agent AI, OpenAI, Google Sheets, Gmail',
        'is_featured': True,
        'display_order': 10,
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
            contribution=(
                'A solo midterm: I designed and built the whole workflow myself in n8n. I set up the Google '
                'Sheets trigger and the service, travel-fee and urgency-fee sheets the agents use as tools, '
                'wrote the instructions and output schema for each of the four agents, added the Code node that '
                'totals the quote, and built the review branches and the Gmail steps.'
            ),
            challenge=(
                'Getting four agents to hand work to each other reliably. Each step depends on the one before '
                'it, so if an agent returned its answer in a different shape, the next step could not use it. I '
                'gave every agent its own structured output parser with a fixed JSON schema, so each one returns '
                'the same fields every time.\n\n'
                'The other hard part was deciding what to do with requests that are vague or outside the '
                'service catalog. Instead of letting the workflow guess and send a wrong quote, If nodes route '
                'those requests, and any the Scheduling Agent cannot schedule, to an email alert for a person '
                'to review.'
            ),
            lessons_learned=(
                'Splitting the job into specialized agents, each with one task and one output format, made the '
                'workflow easier to build, test and fix than a single agent doing everything.\n\n'
                'I also learned to ground the AI in real data: the agents look up services and fees in the '
                "business's own Google Sheets instead of relying on what the model knows, so quotes stay "
                'accurate and prices can change without editing the workflow.'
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
        # Source: ../../Langchain_job_search (README, main.py, job_agent/, preferences.yaml).
        # The job-search agent built in class, as the instructor's list describes it.
        'slug': 'langchain-agent',
        'title': 'LangChain Job Search Agent',
        'summary': (
            'A Python AI agent built with LangChain that searches live job listings on the Adzuna API for the '
            'titles, places and job types I want, drops poor matches, and saves the rest to an Excel file.'
        ),
        'description': (
            'The LangChain Agent project from my AI course, built in class. It runs from the command line, '
            'from either a preferences file or a request typed in plain English.'
        ),
        'category': 'ai',
        'eyebrow': 'AI agent',
        'placeholder_icon': 'workflow',
        'tech_tags': 'Python, LangChain, OpenAI, Adzuna API, Excel',
        'github_url': 'https://github.com/carlosalvarado0661-ops/langchain-job-search',
        'is_featured': True,
        'display_order': 20,
        **_placeholders(
            business_problem=(
                'Job hunting means running the same searches over and over across job titles, cities and job '
                'types, reading listings that do not fit, and copying the good ones into a tracking list by '
                'hand. Application deadlines are also rarely shown in a consistent place.'
            ),
            solution_overview=(
                'My preferences live in a YAML file: job titles, locations (including remote), job types such '
                'as full-time or internship, words the description should mention, words that rule a job out, '
                'and optional salary and posting-age limits. A request can also be typed in plain English with '
                '--ask.\n\n'
                "A LangChain agent (create_agent, using OpenAI's gpt-4o-mini by default) has two tools. "
                'search_jobs calls the Adzuna job search API for one title, location and job type at a time, '
                'cleans each listing, labels its job type, and looks for an application deadline in the '
                'description. save_jobs_to_excel writes the jobs the agent decides to keep into an Excel sheet. '
                'The system prompt tells the agent to run one search per combination, retry once with a broader '
                'search when nothing comes back, drop clear mismatches, and never invent jobs or IDs. The agent '
                'passes only job IDs to the save tool, so it never retypes a listing.\n\n'
                'Each run adds new jobs to jobs.xlsx and skips the ones already saved. A --no-llm mode runs the '
                'same searches directly, without the AI.'
            ),
            tools_used=(
                'Python — the command-line app and the search logic\n'
                'LangChain — create_agent, the @tool decorator and init_chat_model\n'
                'OpenAI gpt-4o-mini — the default model, changeable with LLM_MODEL\n'
                'Adzuna Jobs API — live job listings, called with requests\n'
                'openpyxl — writes and updates the Excel file\n'
                'PyYAML — reads the preferences file\n'
                'python-dotenv — keeps the API keys in a .env file, out of the code'
            ),
            key_features=(
                'Preferences file for job titles, locations, job types, keywords, exclusions, salary and posting age\n'
                'Plain-English requests with --ask\n'
                'One search per title, location and job type, with one broader retry when nothing is found\n'
                'The agent drops clear mismatches, such as the wrong seniority or field\n'
                'Internships found by keyword, since Adzuna has no internship filter\n'
                'Application deadlines read from the job description when one is listed\n'
                'Excel output: title, company, location, job type, due date, salary, description, dates and apply link\n'
                'Each run adds only new jobs; jobs already saved are skipped\n'
                '--no-llm mode that runs the same searches without AI'
            ),
            business_value=(
                'Turns a repetitive search routine into one command and leaves a tidy, de-duplicated spreadsheet '
                'of real listings, each with an apply link.\n\n'
                'Because the save tool only accepts IDs that a search actually returned, every row in the '
                'spreadsheet is a genuine listing, not something the model made up.'
            ),
            contribution=(
                'I built the agent in class by directing an AI coding assistant. My prompt cast it as an AI agent '
                'developer and asked for a LangChain job-search agent in a virtual environment that uses the Adzuna '
                'API and saves matching jobs to Excel, filtered by location, job title, description, job type and '
                "application due date. I kept a log of each prompt, the AI's response and the outcome.\n\n"
                'I then connected the Adzuna and OpenAI keys, ran the agent, and set it up for my own search: data '
                'analyst and software engineer roles in Austin and remote, full-time and internships, mentioning '
                'Python or SQL.'
            ),
            challenge=(
                'The Adzuna API does not give everything the search needed: it has no application-deadline '
                'field, no internship filter, and only a short snippet of each description.\n\n'
                'The code works around it. Internship searches include the word "intern", and each result is '
                'confirmed from its title and description. Deadlines are read from the description with a '
                'pattern that recognizes phrases such as "apply by" or "closing date" followed by a date; jobs '
                'without one are marked "Not specified" instead of guessed.'
            ),
            lessons_learned=(
                'An agent is only as good as its tools: small tools with clear names, arguments and descriptions '
                'make it behave predictably.\n\n'
                'Passing IDs instead of whole listings keeps the model from retyping, and possibly changing, '
                'the data.\n\n'
                'A prompt rule such as "never invent jobs" is stronger when the code enforces it too: the save '
                'tool ignores IDs it has not seen.\n\n'
                'A mode without AI makes it easy to tell an API problem from an agent problem.'
            ),
        ),
    },
    {
        # Source: Carlos's class deck "The 20th Name" (story, characters, posters, prompt revisions),
        # the trailer he published on YouTube, and the clip files in his Downloads folder.
        'slug': 'movie-trailer',
        'title': 'The 20th Name: AI Movie Trailer',
        'summary': (
            'A trailer for "The 20th Name: Some Names Never Die", an original horror, mystery and adventure '
            "story set at Baylor, created entirely with generative AI images and video."
        ),
        'description': (
            'The movie trailer project from my AI course, made in class with two classmates. We wrote the story '
            'and characters, designed three posters, and generated every scene with AI video tools.'
        ),
        'category': 'ai',
        'eyebrow': 'Generative AI video',
        'placeholder_icon': 'media',
        'tech_tags': 'Generative AI, AI video, Prompt engineering, ElevenLabs, Hailuo',
        'video_url': 'https://youtu.be/-qLrx38rNhk',
        'display_order': 30,
        **_placeholders(
            business_problem=(
                'Studios and small creators need posters and trailers to pitch a story long before it is filmed, '
                'and making them the traditional way takes actors, crews, locations and a budget.\n\n'
                'The challenge was to pitch an original movie convincingly with generative AI alone, while keeping '
                'the three main characters recognizable from one image and scene to the next.'
            ),
            solution_overview=(
                'We started by developing the movie itself: the title, a horror, mystery and adventure genre, and '
                'a one-sentence premise. Three college students find a mysterious 100-year-old class photo that '
                'leads them through a series of adventures and ruins, until they realize the hunt is connected '
                'to the disappearance of their classmates, with a final plot twist. The story begins with a '
                "scavenger hunt on Baylor's campus and moves to a hidden catacomb beneath it, for a young-adult "
                'audience, in a historic, mysterious, claustrophobic and suspenseful style.\n\n'
                'That brief became the context for every prompt. Each of the three characters has a role: the '
                'puzzle solver, the skeptic, and the adventurer, which I play. We generated three posters (the hero, '
                'world and mystery posters), each showing all three characters in a different place, using '
                'reference photos so their faces stayed accurate. Then we generated the scenes as short AI video '
                'clips and put them together into the trailer.'
            ),
            tools_used=(
                'Prompt engineering — a written movie brief reused as context in every prompt\n'
                'AI image generation — the title card and three posters, from reference photos of the cast\n'
                'ElevenLabs (Gemini Omni Flash video model) — video clips for the trailer scenes\n'
                'Hailuo 03 — video clips, including the reveal scene\n'
                'YouTube — hosts the finished trailer'
            ),
            key_features=(
                'An original story, characters and setting, developed before anything was generated\n'
                'Three posters (hero, world and mystery), each with all three characters\n'
                'Characters kept consistent across the posters and video scenes\n'
                'A title card with the tagline "Some Names Never Die"\n'
                "A trailer that moves from Baylor's campus to an underground catacomb\n"
                'Documented prompt revisions: what went wrong and how the prompt fixed it'
            ),
            business_value=(
                'Generative AI can turn a pitch into marketing material that an audience can react to before '
                'any money is spent on production: posters, a title card and a trailer.\n\n'
                'It also shows the limits. Consistent characters and exact compositions still take careful '
                'prompting and a human check of every result.'
            ),
            contribution=(
                'I made the trailer in class with two classmates, and I play Carlos, the adventurer. Together we '
                'developed the story and characters, wrote and revised the prompts, generated the posters and '
                'video scenes, and put the trailer together.'
            ),
            challenge=(
                'Getting the AI to follow the brief exactly. Our first poster prompt asked for three posters in '
                'different locations, and the results were not quite right. The revised prompt included the whole '
                'movie brief and described one poster in detail: the tunnel, a wall of faces and names, which '
                'characters look at it, the books, maps and lanterns, the exact title and credit, an eerie mood, '
                'and faces "extremely accurate" to the reference photos.\n\n'
                'In one video scene, asking for "the main characters" looking at the class photo added a fourth '
                'person who also looked like me. Asking for "the three main characters" and "only three people in '
                'the frame" fixed it.'
            ),
            lessons_learned=(
                'Context matters most: giving the model the full movie brief worked far better than a short '
                'request.\n\n'
                'Say what must not happen as clearly as what should, for example "only three people in the frame".\n\n'
                'Reference photos and repeated instructions keep characters consistent, but every result still '
                'needs a human check.\n\n'
                'Planning the story first made every later prompt easier to write.'
            ),
        ),
    },
    {
        # Source: ../ml/ml1.py (Carlos's own script; the other files there are the class exercises).
        # The cover and screenshot are that script's own output, saved on 2026-12-10.
        'slug': 'machine-learning',
        'title': 'Machine Learning: Handwritten Digit Recognition',
        'summary': (
            'A scikit-learn classification model that learns to recognize handwritten digits from 0 to 9, with '
            'a confusion matrix that shows which digits it still confuses.'
        ),
        'description': 'The machine learning classification project from my AI course.',
        'category': 'machine-learning',
        'eyebrow': 'Machine learning',
        'placeholder_icon': 'chart',
        'tech_tags': 'Python, scikit-learn, pandas, seaborn, matplotlib',
        'display_order': 40,
        **_placeholders(
            business_problem=(
                'Many business processes still start with handwriting: forms, checks and delivery slips. Before '
                'a model can read them, it has to learn from labelled examples, be tested on examples it has '
                'never seen, and show where it makes mistakes, not just its overall score.'
            ),
            solution_overview=(
                "The script loads scikit-learn's Digits dataset: 1,797 handwritten digits, each an 8×8 grayscale "
                'image stored as 64 pixel values together with its correct label. It draws a grid of sample digits '
                'with matplotlib, splits the data into a training set and a test set with train_test_split, and '
                'trains a k-nearest neighbors classifier, which labels a new image by comparing it with the most '
                'similar images it has seen.\n\n'
                'The model then predicts the test set. The script compares predicted and expected digits, lists '
                'every wrong prediction, prints the accuracy, and builds a confusion matrix: a 10×10 table of '
                'actual against predicted digits, drawn as a seaborn heatmap. Any number off the diagonal shows '
                'exactly which digits the model mixes up and needs more training on.'
            ),
            tools_used=(
                'Python — the script\n'
                'scikit-learn — the Digits dataset, train_test_split, KNeighborsClassifier, accuracy and '
                'confusion_matrix\n'
                'pandas — puts the confusion matrix in a labelled table\n'
                'seaborn — draws the confusion matrix as a heatmap\n'
                'matplotlib — the grid of sample digits'
            ),
            key_features=(
                'Recognizes handwritten digits from 0 to 9 in 8×8 pixel images\n'
                'Grid of sample digits with their labels\n'
                'Train/test split, so the model is graded on images it has never seen\n'
                'Predicted and expected digits compared side by side\n'
                'List of every misclassified digit\n'
                'Accuracy score\n'
                'Confusion matrix heatmap showing which digits get confused'
            ),
            business_value=(
                'It shows the loop a business needs before trusting a model: train it, test it on new data, and '
                'study the errors. The confusion matrix turns "how accurate is it?" into "which cases need more '
                'examples or a human check?", which is where improvement effort should go.'
            ),
            contribution=(
                'I wrote the digit-recognition script in class, following the classification workflow we covered: '
                'loading and visualizing the data, splitting it, training the model, predicting, and evaluating '
                'it with an accuracy score and a confusion matrix.'
            ),
            challenge=(
                'Getting the evaluation step to run. My first version stopped before the confusion matrix because '
                'of a misspelled import (sklearm), a malformed pandas import, and chart objects used under names '
                'that were never defined; the sample grid was also redrawn inside the loop. Working through the '
                'error messages one at a time, with an AI assistant, got the heatmap working.\n\n'
                'The matrix then showed where the model struggles: 8 was the digit it confused most, reading some '
                '8s as 1, 2, 3 or 9.'
            ),
            lessons_learned=(
                'Accuracy alone hides where a model fails; the confusion matrix shows which digits get confused '
                'and where more training examples would help.\n\n'
                'A model has to be tested on data it has not seen, or its score means nothing.\n\n'
                'k-nearest neighbors is easy to explain: it labels a digit by comparing it with the most similar '
                'examples it has stored.\n\n'
                'Run a script from start to finish early: one typo in an import can stop the whole analysis.'
            ),
        ),
    },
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
        'placeholder_icon': 'web',
        'tech_tags': 'Python, Django, PostgreSQL, JavaScript, Render',
        'github_url': 'https://github.com/carlosalvarado0661-ops/gigo-sports',
        'demo_url': 'https://gigo-sports.onrender.com/',
        'is_featured': True,
        'display_order': 50,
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


# --- Other course projects: published, listed after the five required ones ---------

ADDITIONAL_COURSE_PROJECTS = [
    {
        # An extra n8n project; the required n8n project is ACE Handy Man (instructor's list)
        # (source: n8n_workflows/Job Search.json, published as workflows/job-search-agent.json).
        'slug': 'n8n-agent-workflow',
        'title': 'n8n Job Search Agent',
        'summary': (
            'An AI career-search agent built in n8n: a student describes their major, interests and '
            'preferred location in a chat, and the agent searches live US job listings through the Adzuna API.'
        ),
        'description': (
            'An n8n AI agent I built for my AI course. A student chats with an AI agent, which turns '
            'the conversation into searches of current US job listings, returns the matches in a fixed '
            'format, and saves each listing to a Google Sheet.'
        ),
        'category': 'automation',
        'placeholder_icon': 'workflow',
        'tech_tags': 'n8n, AI Agents, OpenAI, Adzuna API, Google Sheets',
        'display_order': 60,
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
        'display_order': 70,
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


# --- Cover images and screenshots ---------------------------------------------------
# Real images only: screenshots of GIGO Sports' and Learning Log's live sites (taken
# 2026-12-08), the charts Carlos's own ml1.py draws (saved 2026-12-10) and the title card
# and posters from his "The 20th Name" class deck, stored in
# portfolio/seed_media/. A project gets its cover only while it has neither a cover image
# nor alt text, and its screenshots only while it has none, so admin changes are kept.

COVER_IMAGES = {
    'ace-handy-man-services': (
        'ace-handy-man-services.png',
        'The ACE Handy Man n8n workflow: a Google Sheets trigger feeds an Intake Agent, a Pricing Agent, a '
        'Scheduling Agent and a Communications Agent, with review alerts and a final customer estimate email.',
    ),
    'gigo-sports': (
        'gigo-sports.png',
        'The GIGO Sports live site: pickleball events open for registration, grouped by date, each showing '
        'the spots left and a Join button.',
    ),
    'learning-log': (
        'learning-log.png',
        'The Learning Log live site home page: "Track your learning." with a Register button.',
    ),
    'movie-trailer': (
        'movie-trailer.jpg',
        'Title card: "The 20th Name" in gold letters over a dark stone tunnel, with the tagline "Some Names '
        'Never Die" and "Produced by Echo Productions".',
    ),
    'machine-learning': (
        'machine-learning.png',
        'Confusion matrix heatmap of actual against predicted digits 0 to 9. Almost every test digit is on '
        'the diagonal; the few mistakes are mostly 8s read as other digits.',
    ),
}

SCREENSHOTS = {
    'movie-trailer': [
        ('movie-trailer-hero-poster.jpg', 'The hero poster: the three characters on campus with the 1926 class photo.',
         'Movie poster: three students on a campus at sunset holding an old class photo and a compass.'),
        ('movie-trailer-world-poster.jpg', 'The world poster: the hidden entrance to the catacomb beneath campus.',
         'Movie poster: three students with lanterns at an ivy-covered stone archway leading underground.'),
        ('movie-trailer-mystery-poster.jpg', 'The mystery poster: the tunnel wall of old faces and names.',
         'Movie poster: three students in a lantern-lit tunnel studying a wall covered with old portraits and names.'),
    ],
    'machine-learning': [
        (
            'machine-learning-digits.png',
            'Sample handwritten digits from the training data, each labelled with its correct value.',
            'A grid of 24 handwritten digits, 8 by 8 pixels each, labelled 0 to 9.',
        ),
        (
            'machine-learning-confusion-matrix.png',
            'Confusion matrix: rows are the actual digits, columns the predicted ones. Numbers off the '
            'diagonal are mistakes.',
            'Confusion matrix heatmap of actual against predicted digits 0 to 9.',
        ),
    ],
}


# --- Earlier seeded values ----------------------------------------------------------
# `seed_portfolio` replaces a field with its new seed text only while the field still
# holds exactly what an earlier version of this file put there, or a standard
# placeholder. Anything Carlos has written himself is never touched.

PREVIOUS_SEED_VALUES = {
    'langchain-agent': {
        'github_url': '',
    },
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


# --- Profile --------------------------------------------------------------------
# Identity fields already have these values as model defaults; the rest start blank
# and are filled only while every one of them is still blank (see seed_portfolio).

PROFILE_IDENTITY_FIELDS = {'full_name', 'headline', 'university', 'location', 'class_label', 'tagline'}

# Carlos's headshot and home-page banner (portfolio/seed_media/profile/, camera metadata
# removed). Each is attached once, while the field is empty; one he clears stays cleared.
PROFILE_IMAGES = {
    'headshot': 'headshot.jpg',
    'cover_image': 'cover-banner.jpg',
}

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
            ('Generative AI media', ['movie-trailer']),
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
            ('Django', ['gigo-sports', 'learning-log']),
            ('SQL', []),
            ('HTML and CSS', ['gigo-sports', 'learning-log']),
            ('JavaScript', ['n8n-agent-workflow', 'ace-handy-man-services', 'gigo-sports']),
            ('REST APIs', ['n8n-agent-workflow', 'langchain-agent']),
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
            ('Excel', ['langchain-agent']),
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
