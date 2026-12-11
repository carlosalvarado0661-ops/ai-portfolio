"""
Django admin: where the portfolio's content is managed without editing code.

Projects can be reordered, featured and published straight from the list. The
Profile is a single record (photo, banner, résumé, links). Contact messages arrive
here as an inbox.
"""

from django import forms
from django.contrib import admin
from django.utils.html import format_html

from . import n8n
from .models import (
    ContactMessage,
    Experience,
    Profile,
    Project,
    ProjectImage,
    Skill,
    SkillCategory,
    WorkflowShowcase,
)


def image_preview(field_file, height=80):
    if not field_file:
        return '—'
    return format_html(
        '<img src="{}" alt="" style="height:{}px;border-radius:6px;border:1px solid #E2E8E3">',
        field_file.url, height,
    )


# --- Projects -------------------------------------------------------------------


class ProjectImageInline(admin.TabularInline):
    model = ProjectImage
    extra = 1
    fields = ('preview', 'image', 'caption', 'alt_text', 'order')
    readonly_fields = ('preview',)

    @admin.display(description='Preview')
    def preview(self, obj):
        return image_preview(obj.image, 60)


def workflow_file_choices():
    return [('', '— choose a sanitized workflow —')] + [(name, name) for name in n8n.available_files()]


class WorkflowShowcaseForm(forms.ModelForm):
    # A dropdown of the files in portfolio/workflows/, read each time the form opens.
    workflow_file = forms.ChoiceField(
        choices=workflow_file_choices,
        help_text='Sanitized exports in portfolio/workflows/. Add one with: '
                  'python manage.py sanitize_workflow "n8n_workflows/<export>.json" --slug <name>',
    )

    class Meta:
        model = WorkflowShowcase
        fields = '__all__'


class WorkflowShowcaseInline(admin.StackedInline):
    model = WorkflowShowcase
    form = WorkflowShowcaseForm
    extra = 0
    max_num = 1
    # Django capitalizes the first letter of inline headings, so the name must not start with 'n8n'.
    verbose_name = 'Workflow showcase (n8n viewer, JSON download and live demo)'
    verbose_name_plural = verbose_name
    fields = (
        'workflow_file', 'live_demo', 'allow_download', 'architecture', 'technical_explanation',
        'fallback_preview', 'fallback_image', 'fallback_image_alt',
    )
    readonly_fields = ('fallback_preview',)

    @admin.display(description='Current fallback screenshot')
    def fallback_preview(self, obj):
        return image_preview(obj.fallback_image, 80) if obj else '—'


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = (
        'title', 'project_type', 'category', 'is_featured', 'is_published',
        'needs_review', 'display_order', 'updated_at',
    )
    list_editable = ('is_featured', 'is_published', 'display_order')
    list_filter = ('project_type', 'category', 'is_published', 'is_featured', 'needs_review')
    search_fields = ('title', 'summary', 'tech_tags', 'tools_used')
    prepopulated_fields = {'slug': ('title',)}
    readonly_fields = ('cover_preview', 'created_at', 'updated_at')
    inlines = [WorkflowShowcaseInline, ProjectImageInline]
    actions = ['publish', 'unpublish']
    save_on_top = True
    fieldsets = (
        ('Card and header', {
            'fields': (
                'title', 'slug', 'summary', 'description', 'category', 'eyebrow',
                'project_type', 'tech_tags', 'placeholder_icon',
            ),
        }),
        ('Case study', {
            'description': 'Each field is one section of the project page, in this order. '
                           'Text starting with "[Placeholder" is shown greyed out until replaced.',
            'fields': (
                'business_problem', 'solution_overview', 'tools_used', 'key_features',
                'contribution', 'challenge', 'lessons_learned', 'business_value',
            ),
        }),
        ('Screenshot and links', {
            'fields': ('cover_preview', 'cover_image', 'cover_image_alt', 'video_url', 'github_url', 'demo_url'),
        }),
        ('Publishing', {
            'fields': ('is_published', 'is_featured', 'needs_review', 'display_order', 'created_at', 'updated_at'),
        }),
    )

    @admin.display(description='Current cover')
    def cover_preview(self, obj):
        return image_preview(obj.cover_image, 120)

    @admin.action(description='Publish selected projects')
    def publish(self, request, queryset):
        updated = queryset.update(is_published=True)
        self.message_user(request, f'{updated} project(s) published.')

    @admin.action(description='Unpublish selected projects (make drafts)')
    def unpublish(self, request, queryset):
        updated = queryset.update(is_published=False)
        self.message_user(request, f'{updated} project(s) moved to drafts.')


# --- Profile --------------------------------------------------------------------


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    readonly_fields = ('headshot_preview', 'cover_preview', 'updated_at')
    fieldsets = (
        ('Identity', {
            'fields': ('full_name', 'headline', 'university', 'location', 'class_label', 'tagline'),
        }),
        ('Photo and banner', {
            'fields': (
                'headshot_preview', 'headshot', 'cover_preview', 'cover_image',
                'banner_title', 'banner_subtitle', 'banner_note',
            ),
        }),
        ('About', {
            'fields': ('short_bio', 'about_intro', 'career_interests', 'entrepreneurial_interests', 'approach'),
        }),
        ('Résumé and contact links', {
            'description': 'Links and buttons appear on the site only once filled in.',
            'fields': ('resume_pdf', 'email', 'linkedin_url', 'github_url'),
        }),
        ('Search engines', {'fields': ('meta_description', 'updated_at')}),
    )

    @admin.display(description='Current photo')
    def headshot_preview(self, obj):
        return image_preview(obj.headshot, 120)

    @admin.display(description='Current banner image')
    def cover_preview(self, obj):
        return image_preview(obj.cover_image, 80)

    # Only one profile exists: no adding a second one, no deleting it.
    def has_add_permission(self, request):
        return not Profile.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False


# --- Skills ---------------------------------------------------------------------


class SkillInline(admin.TabularInline):
    model = Skill
    extra = 1
    fields = ('name', 'order', 'is_visible')


@admin.register(SkillCategory)
class SkillCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'order', 'skill_count')
    list_editable = ('order',)
    prepopulated_fields = {'slug': ('name',)}
    inlines = [SkillInline]

    @admin.display(description='Skills')
    def skill_count(self, obj):
        return obj.skills.count()


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'order', 'is_visible')
    list_editable = ('order', 'is_visible')
    list_filter = ('category', 'is_visible')
    search_fields = ('name',)
    filter_horizontal = ('projects',)


# --- Experience -----------------------------------------------------------------


@admin.register(Experience)
class ExperienceAdmin(admin.ModelAdmin):
    list_display = ('organization', 'title', 'kind', 'date_label', 'order', 'is_published')
    list_editable = ('order', 'is_published')
    list_filter = ('kind', 'is_published')
    search_fields = ('organization', 'title', 'description')


# --- Contact messages -----------------------------------------------------------


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ('subject', 'name', 'email', 'created_at', 'is_read')
    list_filter = ('is_read', 'created_at')
    search_fields = ('name', 'email', 'subject', 'message')
    readonly_fields = ('name', 'email', 'subject', 'message', 'created_at')
    fields = ('name', 'email', 'subject', 'message', 'created_at', 'is_read')
    actions = ['mark_read', 'mark_unread']
    date_hierarchy = 'created_at'

    def has_add_permission(self, request):
        return False  # messages only come from the contact form

    @admin.action(description='Mark selected messages as read')
    def mark_read(self, request, queryset):
        queryset.update(is_read=True)

    @admin.action(description='Mark selected messages as unread')
    def mark_unread(self, request, queryset):
        queryset.update(is_read=False)
