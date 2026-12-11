"""
Database models for the portfolio.

    Project           one case study (the six course projects and later ones)
    WorkflowShowcase  an n8n workflow shown on a project page (viewer, download, live demo)
    ProjectImage      extra screenshots for a project
    Profile         the single "about me" record: name, photo, résumé, links
    SkillCategory   a group of skills (AI, Software Development, ...)
    Skill           one skill, linked to the projects that use it
    Experience      a timeline entry: education, work or certification
    ContactMessage  a message sent through the contact form

Everything here is editable in the Django admin, so the site's content can change
without touching code.
"""

from django.db import models
from django.urls import reverse

from . import n8n
from .validators import IMAGE_VALIDATORS, PDF_VALIDATORS, validate_workflow_file, validate_youtube_url, youtube_id

PLACEHOLDER_PREFIX = '[Placeholder'


def split_lines(text):
    """Non-empty, stripped lines of a text field (used for bullet lists)."""
    return [line.strip().lstrip('-•').strip() for line in (text or '').splitlines() if line.strip()]


def is_placeholder(text):
    return (text or '').lstrip().startswith(PLACEHOLDER_PREFIX)


# --- Projects -------------------------------------------------------------------


class ProjectQuerySet(models.QuerySet):
    def published(self):
        return self.filter(is_published=True)

    def visible_to(self, user):
        """Visitors see published projects; staff also see drafts."""
        return self if user.is_staff else self.published()


class Project(models.Model):
    class Category(models.TextChoices):
        AI = 'ai', 'Artificial Intelligence'
        AUTOMATION = 'automation', 'AI & Automation'
        MACHINE_LEARNING = 'machine-learning', 'Machine Learning'
        WEB_DEVELOPMENT = 'web-development', 'Web Development'

    class ProjectType(models.TextChoices):
        COURSE = 'course', 'AI course project'
        PROFESSIONAL = 'professional', 'Professional project'
        INDEPENDENT = 'independent', 'Independent project'

    class Icon(models.TextChoices):
        CHAT = 'chat', 'Chat bubble'
        WORKFLOW = 'workflow', 'Workflow nodes'
        MEDIA = 'media', 'Image / media'
        CHART = 'chart', 'Bar chart'
        WEB = 'web', 'Browser window'

    # Identity
    title = models.CharField(max_length=150)
    slug = models.SlugField(max_length=160, unique=True, help_text='Used in the URL: /projects/<slug>/')
    summary = models.CharField(max_length=300, help_text='One sentence shown on cards and under the title.')
    description = models.TextField(blank=True, help_text='Optional short overview paragraph at the top of the case study.')

    # Classification
    category = models.CharField(max_length=30, choices=Category.choices, help_text='Drives the filters on the Projects page.')
    eyebrow = models.CharField(
        max_length=60, blank=True,
        help_text='Optional label above the title (e.g. "Generative AI"). Defaults to the category name.',
    )
    project_type = models.CharField(max_length=20, choices=ProjectType.choices, default=ProjectType.COURSE)
    tech_tags = models.CharField(max_length=200, blank=True, help_text='Comma-separated, e.g. "Python, LangChain". Shown as chips.')
    placeholder_icon = models.CharField(
        max_length=20, choices=Icon.choices, default=Icon.WEB,
        help_text='Line illustration shown when there is no cover image.',
    )

    # Case study sections (the professor's required structure)
    business_problem = models.TextField(blank=True)
    solution_overview = models.TextField(blank=True)
    tools_used = models.TextField(blank=True, help_text='One tool per line. Optionally "Tool — what it was used for".')
    key_features = models.TextField(blank=True, help_text='One feature per line.')
    contribution = models.TextField('my role and contribution', blank=True)
    challenge = models.TextField('biggest challenge', blank=True)
    lessons_learned = models.TextField('what I learned', blank=True)
    business_value = models.TextField(blank=True)

    # Media and links
    cover_image = models.ImageField(upload_to='projects/covers/', blank=True, validators=IMAGE_VALIDATORS)
    cover_image_alt = models.CharField(max_length=200, blank=True, help_text='Describe the screenshot for screen readers.')
    github_url = models.URLField('GitHub URL', blank=True)
    demo_url = models.URLField('live demo URL', blank=True)
    video_url = models.URLField(
        'video (YouTube link)', blank=True, validators=[validate_youtube_url],
        help_text='Optional. A YouTube link (public or unlisted); the video plays at the top of the case study.',
    )

    # Publishing
    is_featured = models.BooleanField('featured on home page', default=False)
    is_published = models.BooleanField('published', default=False)
    needs_review = models.BooleanField(
        default=False, help_text='Still contains placeholder text. Only staff see this flag on the site.',
    )
    display_order = models.PositiveIntegerField(default=100, help_text='Lower numbers appear first.')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    # Lets `manage.py seed_portfolio` recognise the projects it created even after
    # their title or slug is edited, so it never creates duplicates.
    seed_key = models.CharField(max_length=60, blank=True, editable=False, db_index=True)

    objects = ProjectQuerySet.as_manager()

    class Meta:
        ordering = ['display_order', 'title']

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('portfolio:project_detail', args=[self.slug])

    @property
    def display_label(self):
        return self.eyebrow or self.get_category_display()

    @property
    def is_course_project(self):
        return self.project_type == self.ProjectType.COURSE

    @property
    def cover_url(self):
        return self.cover_image.url if self.cover_image else ''

    @property
    def video_embed_url(self):
        """Privacy-enhanced YouTube player URL for video_url, or ''."""
        video = youtube_id(self.video_url)
        return f'https://www.youtube-nocookie.com/embed/{video}?rel=0' if video else ''

    def tag_list(self):
        return [tag.strip() for tag in self.tech_tags.split(',') if tag.strip()]

    def feature_list(self):
        return split_lines(self.key_features)

    def tool_list(self):
        """[(tool, detail)] from lines like "LangChain — agent framework"."""
        tools = []
        for line in split_lines(self.tools_used):
            if is_placeholder(line):
                tools.append((line, ''))
                continue
            for separator in (' — ', ' – ', ' - ', ': '):
                if separator in line:
                    name, detail = line.split(separator, 1)
                    tools.append((name.strip(), detail.strip()))
                    break
            else:
                tools.append((line, ''))
        return tools


class WorkflowShowcase(models.Model):
    """An n8n workflow shown on a project page: interactive viewer, static diagram,
    sanitized download and, optionally, a live demo.

    The workflow file is a sanitized copy in portfolio/workflows/, made with
    `python manage.py sanitize_workflow`. Projects without a showcase are unchanged.
    """

    class LiveDemo(models.TextChoices):
        NONE = '', 'No live demo'
        JOB_SEARCH = 'job_search', 'Job search chat (n8n webhook)'

    project = models.OneToOneField(Project, on_delete=models.CASCADE, related_name='workflow')
    workflow_file = models.CharField(
        max_length=100, validators=[validate_workflow_file],
        help_text='Sanitized export in portfolio/workflows/ (create one with manage.py sanitize_workflow).',
    )
    architecture = models.TextField(
        'workflow architecture', blank=True, help_text='How the nodes fit together. Shown above the interactive viewer.',
    )
    technical_explanation = models.TextField(blank=True, help_text='How it works under the hood.')
    fallback_image = models.ImageField(
        'fallback screenshot', upload_to='projects/workflows/', blank=True, validators=IMAGE_VALIDATORS,
        help_text='Optional screenshot of the n8n canvas. Without one, a diagram is drawn from the workflow file.',
    )
    fallback_image_alt = models.CharField(max_length=200, blank=True)
    allow_download = models.BooleanField(
        'offer sanitized JSON download', default=True,
        help_text='Visitors can download the sanitized workflow and import it into their own n8n.',
    )
    live_demo = models.CharField(max_length=30, choices=LiveDemo.choices, blank=True, default=LiveDemo.NONE)

    class Meta:
        verbose_name = 'n8n workflow'

    def __str__(self):
        return f'Workflow for {self.project}'

    def load(self):
        return n8n.load(self.workflow_file)


class ProjectImage(models.Model):
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='projects/screenshots/', validators=IMAGE_VALIDATORS)
    caption = models.CharField(max_length=200, blank=True)
    alt_text = models.CharField(max_length=200, blank=True, help_text='Describe the image for screen readers.')
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order', 'id']
        verbose_name = 'screenshot'

    def __str__(self):
        return self.caption or f'Screenshot of {self.project}'

    @property
    def alt(self):
        return self.alt_text or self.caption or f'Screenshot of {self.project}'


# --- Profile --------------------------------------------------------------------


class Profile(models.Model):
    """The site owner's details. There is only ever one row (pk=1)."""

    full_name = models.CharField(max_length=100, default='Carlos Alvarado')
    headline = models.CharField(max_length=150, default='Finance & Management Information Systems')
    university = models.CharField(max_length=100, default='Baylor University')
    location = models.CharField(max_length=100, default='Waco, Texas')
    class_label = models.CharField(max_length=50, default='Class of 2027')
    tagline = models.CharField(
        max_length=250,
        default='Bridging the gap between business and technology through artificial intelligence, '
                'data analytics, and software development.',
    )

    # About page
    short_bio = models.TextField(blank=True, help_text='Short About Me preview on the home page.')
    about_intro = models.TextField('personal introduction', blank=True)
    career_interests = models.TextField(blank=True)
    entrepreneurial_interests = models.TextField(blank=True)
    approach = models.TextField('approach to solving business problems', blank=True)

    # Images and résumé
    headshot = models.ImageField(upload_to='profile/', blank=True, validators=IMAGE_VALIDATORS)
    cover_image = models.ImageField(
        'cover banner image', upload_to='profile/', blank=True, validators=IMAGE_VALIDATORS,
        help_text='Optional. Replaces the green geometric banner on the home page.',
    )
    banner_title = models.CharField(max_length=100, default='Business meets technology.')
    banner_subtitle = models.CharField(max_length=100, default='Finance / AI / Innovation')
    banner_note = models.CharField(max_length=100, blank=True, default='Baylor University · 2027')
    resume_pdf = models.FileField('résumé PDF', upload_to='resume/', blank=True, validators=PDF_VALIDATORS)

    # Contact links: each one appears on the site only once it is filled in.
    email = models.EmailField('public email', blank=True)
    linkedin_url = models.URLField('LinkedIn URL', blank=True)
    github_url = models.URLField('GitHub URL', blank=True)

    meta_description = models.CharField(
        max_length=160, blank=True,
        default='Portfolio of Carlos Alvarado, Finance and Management Information Systems student at '
                'Baylor University: AI, automation, data and software projects.',
        help_text='Search-engine description of the site (up to 160 characters).',
    )
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'profile'
        verbose_name_plural = 'profile'

    def __str__(self):
        return self.full_name

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    @classmethod
    def load(cls):
        profile, _ = cls.objects.get_or_create(pk=1)
        return profile

    @property
    def first_name(self):
        return self.full_name.split()[0] if self.full_name else ''

    @property
    def initials(self):
        return ''.join(part[0] for part in self.full_name.split()[:2]).upper()


# --- Skills ---------------------------------------------------------------------


class SkillCategory(models.Model):
    name = models.CharField(max_length=80, unique=True)
    slug = models.SlugField(max_length=80, unique=True)
    description = models.TextField(blank=True, help_text='One or two sentences shown on the home and Skills pages.')
    icon = models.CharField(
        max_length=40, default='lightbulb',
        help_text='Bootstrap Icons name, e.g. "cpu", "code-slash", "graph-up", "briefcase".',
    )
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order', 'name']
        verbose_name_plural = 'skill categories'

    def __str__(self):
        return self.name


class Skill(models.Model):
    category = models.ForeignKey(SkillCategory, on_delete=models.CASCADE, related_name='skills')
    name = models.CharField(max_length=80)
    projects = models.ManyToManyField(
        Project, blank=True, related_name='skills', help_text='Portfolio projects that demonstrate this skill.',
    )
    order = models.PositiveIntegerField(default=0)
    is_visible = models.BooleanField('visible', default=True)

    class Meta:
        ordering = ['category__order', 'order', 'name']
        constraints = [models.UniqueConstraint(fields=['category', 'name'], name='unique_skill_per_category')]

    def __str__(self):
        return self.name


# --- Experience -----------------------------------------------------------------


class ExperienceQuerySet(models.QuerySet):
    def published(self):
        return self.filter(is_published=True)


class Experience(models.Model):
    class Kind(models.TextChoices):
        EDUCATION = 'education', 'Education'
        WORK = 'work', 'Professional experience'
        CERTIFICATION = 'certification', 'Certification'

    kind = models.CharField(max_length=20, choices=Kind.choices, default=Kind.WORK)
    organization = models.CharField(max_length=150)
    title = models.CharField('role, degree or certificate', max_length=150, blank=True)
    location = models.CharField(max_length=100, blank=True)
    date_label = models.CharField(max_length=60, blank=True, help_text='Free text, e.g. "Jun 2024 – Aug 2024".')
    description = models.TextField(blank=True, help_text='One bullet point per line.')
    order = models.PositiveIntegerField(default=0, help_text='Lower numbers appear first.')
    is_published = models.BooleanField('published', default=True)

    objects = ExperienceQuerySet.as_manager()

    class Meta:
        ordering = ['order', 'id']
        verbose_name = 'timeline entry'
        verbose_name_plural = 'timeline (education & experience)'

    def __str__(self):
        return f'{self.organization} — {self.title}' if self.title else self.organization

    def bullets(self):
        return split_lines(self.description)


# --- Contact --------------------------------------------------------------------


class ContactMessage(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    subject = models.CharField(max_length=150)
    message = models.TextField(max_length=5000)
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField('read', default=False)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.name}: {self.subject}'
