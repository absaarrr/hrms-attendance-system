from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class TaskType(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

    class Meta:
        ordering = ['name']
        verbose_name = 'Task Type'
        verbose_name_plural = 'Task Types'


class Priority(models.Model):
    LEVEL_CHOICES = [
        (1, '1 - Low'),
        (2, '2 - Medium'),
        (3, '3 - High'),
        (4, '4 - Critical'),
    ]
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    level = models.PositiveIntegerField(choices=LEVEL_CHOICES, default=1)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

    class Meta:
        ordering = ['level']
        verbose_name = 'Priority'
        verbose_name_plural = 'Priorities'


class Severity(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

    class Meta:
        ordering = ['name']
        verbose_name = 'Severity'
        verbose_name_plural = 'Severities'


class TaskState(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    is_closed = models.BooleanField(
        default=False,
        help_text='Mark as True for terminal states like Resolved/Closed'
    )
    is_active = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0, help_text='Display order')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

    class Meta:
        ordering = ['order', 'name']
        verbose_name = 'Task State'
        verbose_name_plural = 'Task States'


class Task(models.Model):
    # Auto-increment ticket number
    ticket_number = models.CharField(max_length=20, unique=True, blank=True)

    title = models.CharField(max_length=300)
    description = models.TextField()

    task_type = models.ForeignKey(
        TaskType, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='tasks'
    )
    priority = models.ForeignKey(
        Priority, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='tasks'
    )
    severity = models.ForeignKey(
        Severity, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='tasks'
    )
    state = models.ForeignKey(
        TaskState, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='tasks'
    )

    owner = models.ForeignKey(
        User, on_delete=models.CASCADE,
        related_name='owned_tasks'
    )
    assigned_to = models.ForeignKey(
        User, on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='assigned_tasks'
    )

    due_date = models.DateField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"[{self.ticket_number}] {self.title}"

    @property
    def age_days(self):
        delta = timezone.now() - self.created_at
        return delta.days

    @property
    def age_display(self):
        days = self.age_days
        if days == 0:
            return 'Today'
        elif days == 1:
            return '1 day'
        elif days < 30:
            return f'{days} days'
        elif days < 365:
            months = days // 30
            return f'{months} month{"s" if months > 1 else ""}'
        else:
            years = days // 365
            return f'{years} year{"s" if years > 1 else ""}'

    @property
    def is_overdue(self):
        if self.due_date and not (self.state and self.state.is_closed):
            from datetime import date
            return date.today() > self.due_date
        return False

    def save(self, *args, **kwargs):
        if not self.ticket_number:
            # Generate ticket number: TKT-00001
            last = Task.objects.order_by('-id').first()
            next_id = (last.id + 1) if last else 1
            self.ticket_number = f'TKT-{next_id:05d}'
        super().save(*args, **kwargs)

    def can_edit(self, user):
        """Check if a user has permission to edit this task."""
        return user == self.owner or user == self.assigned_to or user.is_superuser

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Task'
        verbose_name_plural = 'Tasks'


class TaskComment(models.Model):
    task = models.ForeignKey(
        Task, on_delete=models.CASCADE,
        related_name='comments'
    )
    author = models.ForeignKey(
        User, on_delete=models.CASCADE,
        related_name='task_comments'
    )
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f'Comment by {self.author.username} on {self.task.ticket_number}'

    class Meta:
        ordering = ['created_at']


class TaskHistory(models.Model):
    task = models.ForeignKey(
        Task, on_delete=models.CASCADE,
        related_name='history'
    )
    changed_by = models.ForeignKey(
        User, on_delete=models.SET_NULL,
        null=True, related_name='task_history_changes'
    )
    field_name = models.CharField(max_length=100)
    old_value = models.TextField(blank=True, null=True)
    new_value = models.TextField(blank=True, null=True)
    changed_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.task.ticket_number} - {self.field_name} changed'

    class Meta:
        ordering = ['-changed_at']
        verbose_name = 'Task History'
        verbose_name_plural = 'Task Histories'
