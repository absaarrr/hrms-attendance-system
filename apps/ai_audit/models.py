from django.db import models
from django.contrib.auth.models import User


class AIActionLog(models.Model):
    ACTION_TYPES = [
        ('create', 'Create'),
        ('update', 'Update'),
        ('delete', 'Delete'),
        ('query',  'Query'),
        ('report', 'Report'),
    ]

    action_type = models.CharField(max_length=20, choices=ACTION_TYPES)
    model_name = models.CharField(max_length=100)
    object_id = models.CharField(max_length=50, blank=True, null=True)
    object_repr = models.CharField(max_length=300, blank=True)   # human-readable label
    previous_state = models.JSONField(default=dict, blank=True, null=True)
    new_state = models.JSONField(default=dict, blank=True, null=True)
    executed_by = models.CharField(max_length=100, default='AI')
    user = models.ForeignKey(
        User, on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='ai_action_logs',
        help_text='Human user who triggered this AI action'
    )
    timestamp = models.DateTimeField(auto_now_add=True)
    reverted = models.BooleanField(default=False)
    revert_note = models.TextField(blank=True)

    def __str__(self):
        return f'[{self.action_type.upper()}] {self.model_name} #{self.object_id}'

    class Meta:
        ordering = ['-timestamp']
        verbose_name = 'AI Action Log'
        verbose_name_plural = 'AI Action Logs'
