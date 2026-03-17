from django.db import models
from django.contrib.auth.models import User


class SQLQueryLog(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='sql_query_logs'
    )
    query_text = models.TextField()
    executed_at = models.DateTimeField(auto_now_add=True)
    success = models.BooleanField(default=False)
    error_message = models.TextField(blank=True, null=True)
    row_count = models.IntegerField(default=0)
    execution_time_ms = models.FloatField(default=0.0)

    def __str__(self):
        status = 'OK' if self.success else 'FAIL'
        return f'[{status}] {self.user} — {self.executed_at:%Y-%m-%d %H:%M:%S}'

    class Meta:
        ordering = ['-executed_at']
        verbose_name = 'SQL Query Log'
        verbose_name_plural = 'SQL Query Logs'
