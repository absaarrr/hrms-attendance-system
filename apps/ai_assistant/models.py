from django.db import models
from django.contrib.auth.models import User


class ChatSession(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='chat_sessions')
    title = models.CharField(max_length=200, default='New Chat')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f'{self.user.username} — {self.title}'

    class Meta:
        ordering = ['-updated_at']


class ChatMessage(models.Model):
    ROLE_CHOICES = [
        ('user', 'User'),
        ('assistant', 'Assistant'),
        ('system', 'System'),
    ]
    session = models.ForeignKey(ChatSession, on_delete=models.CASCADE, related_name='messages')
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)
    content = models.TextField()
    intent = models.CharField(max_length=100, blank=True, null=True)   # detected intent
    meta = models.JSONField(default=dict, blank=True)                   # extra structured data
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'[{self.role}] {self.content[:60]}'

    class Meta:
        ordering = ['created_at']


class AIReport(models.Model):
    REPORT_TYPES = [
        ('attendance', 'Attendance Report'),
        ('workload', 'Workload Report'),
        ('department', 'Department Report'),
        ('task_completion', 'Task Completion Report'),
        ('employee_engagement', 'Employee Engagement Report'),
    ]
    generated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    report_type = models.CharField(max_length=50, choices=REPORT_TYPES)
    title = models.CharField(max_length=200)
    period_label = models.CharField(max_length=100, blank=True)
    csv_file = models.FileField(upload_to='ai_reports/', blank=True, null=True)
    excel_file = models.FileField(upload_to='ai_reports/', blank=True, null=True)
    graph_file = models.ImageField(upload_to='ai_reports/', blank=True, null=True)
    summary = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.title} ({self.created_at:%Y-%m-%d})'

    class Meta:
        ordering = ['-created_at']
