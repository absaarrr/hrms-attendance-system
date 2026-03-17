from django.db import models
from django.contrib.auth.models import User
from django.utils.text import slugify


class FAQCategory(models.Model):
    ICON_CHOICES = [
        ('bi-rocket-takeoff',    'Getting Started'),
        ('bi-people',            'Employees'),
        ('bi-building',          'Departments'),
        ('bi-calendar-check',    'Attendance'),
        ('bi-calendar-x',        'Leave'),
        ('bi-ticket-perforated', 'Tasks'),
        ('bi-cash-stack',        'Payroll'),
        ('bi-bar-chart-line',    'Reports'),
        ('bi-terminal',          'SQL Console'),
        ('bi-robot',             'AI Assistant'),
        ('bi-shield-lock',       'Roles & Permissions'),
        ('bi-bell',              'Notifications'),
        ('bi-gear',              'System Admin'),
        ('bi-arrow-down-up',     'Import / Export'),
        ('bi-speedometer2',      'Performance'),
        ('bi-wrench-adjustable', 'Troubleshooting'),
    ]

    name        = models.CharField(max_length=120, unique=True)
    slug        = models.SlugField(max_length=120, unique=True, blank=True)
    description = models.TextField(blank=True)
    icon        = models.CharField(max_length=60, default='bi-question-circle')
    color       = models.CharField(max_length=30, default='#2563eb',
                                   help_text='Hex color for category badge')
    order       = models.PositiveIntegerField(default=0)
    is_active   = models.BooleanField(default=True)
    created_at  = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

    @property
    def article_count(self):
        return self.articles.filter(is_published=True).count()

    class Meta:
        ordering = ['order', 'name']
        verbose_name = 'FAQ Category'
        verbose_name_plural = 'FAQ Categories'


class FAQArticle(models.Model):
    category      = models.ForeignKey(FAQCategory, on_delete=models.CASCADE, related_name='articles')
    title         = models.CharField(max_length=300)
    slug          = models.SlugField(max_length=300, unique=True, blank=True)
    short_answer  = models.TextField(help_text='One-line summary shown in search results')
    content       = models.TextField(help_text='Full article content (supports HTML)')
    # Role permissions (which roles can perform this action)
    role_admin        = models.BooleanField(default=True,  verbose_name='Admin can do this')
    role_hr           = models.BooleanField(default=False, verbose_name='HR Manager can do this')
    role_supervisor   = models.BooleanField(default=False, verbose_name='Supervisor can do this')
    role_employee     = models.BooleanField(default=False, verbose_name='Employee can do this')
    # Metadata
    is_published  = models.BooleanField(default=True)
    is_featured   = models.BooleanField(default=False,
                                        help_text='Show in Popular Questions on homepage')
    view_count    = models.PositiveIntegerField(default=0)
    order         = models.PositiveIntegerField(default=0)
    created_at    = models.DateTimeField(auto_now_add=True)
    updated_at    = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.title)
            slug = base
            n = 1
            while FAQArticle.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base}-{n}"
                n += 1
            self.slug = slug
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title

    class Meta:
        ordering = ['order', 'title']
        verbose_name = 'FAQ Article'
        verbose_name_plural = 'FAQ Articles'


class ArticleFeedback(models.Model):
    article    = models.ForeignKey(FAQArticle, on_delete=models.CASCADE, related_name='feedback')
    user       = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    helpful    = models.BooleanField()  # True = helpful, False = not helpful
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['article', 'user']
        verbose_name = 'Article Feedback'
