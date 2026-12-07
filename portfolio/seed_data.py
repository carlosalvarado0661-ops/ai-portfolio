"""
Starting content for the portfolio, loaded by `python manage.py seed_portfolio`.

Rules followed here:
  * Facts come only from the course code itself (../langchain_project_1, ../ml and
    ../n8n) or from information Carlos provided. Nothing is invented.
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
        'slug': 'n8n-agent-workflow',
        'title': 'n8n Agent Workflow',
        'summary': 'An AI agent workflow built in n8n, a visual automation platform, self-hosted with Docker.',
        'category': 'automation',
        'placeholder_icon': 'workflow',
        'tech_tags': 'n8n, Agents',
        'is_featured': True,
        'display_order': 20,
        **_placeholders(
            tools_used=(
                'n8n 2.35.7 — visual workflow and AI agent builder\n'
                'Docker Compose — runs n8n locally in a container, with a named volume that keeps '
                'workflows between restarts\n'
                '[Placeholder: Add the AI model, APIs, and other services the workflow connects to, one per line.]'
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
    {
        'slug': 'gigo-sports',
        'title': 'GIGO Sports',
        'summary': (
            'A Django web app for running pickleball multiweek leagues and tournaments, with tools for '
            'directors, players, and spectators.'
        ),
        'category': 'web-development',
        'project_type': 'independent',
        'placeholder_icon': 'web',
        'tech_tags': 'Python, Django',
        'display_order': 140,
        **_placeholders(
            business_problem=(
                'A pickleball director wants to decide exactly how much play happens each week within the '
                'courts and hours available. Players need to find an event, join quickly from their phones, '
                'see where to play, and follow the standings.'
            ),
            tools_used=(
                'Python and Django — models, views, forms, authentication and server-rendered templates\n'
                'SQLite — local database\n'
                'PostgreSQL — database for the Render deployment\n'
                + P_TOOLS
            ),
            key_features=(
                'Directors: a weekly planner and an organizer dashboard\n'
                'Players: a phone-first Join flow and a "my next match" view\n'
                'Spectators: live scores and standings\n'
                'Supports both multiweek leagues and tournaments'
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
            ('AI agents', ['n8n-agent-workflow', 'langchain-agent']),
            ('LangChain', ['langchain-agent']),
            ('n8n', ['n8n-agent-workflow']),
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
            ('Python', ['langchain-agent', 'machine-learning']),
            ('Django', ['campus-skillswap']),
            ('SQL', ['campus-skillswap']),
            ('HTML and CSS', []),
            ('JavaScript', []),
            ('REST APIs', []),
            ('Git and GitHub', []),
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
