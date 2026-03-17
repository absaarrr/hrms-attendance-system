from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ('auth', '0012_alter_user_first_name_max_length'),
    ]

    operations = [
        migrations.CreateModel(
            name='Notification',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('title', models.CharField(max_length=200)),
                ('message', models.TextField()),
                ('notification_type', models.CharField(choices=[
                    ('task_assigned', 'Task Assigned'), ('task_created', 'Task Created'),
                    ('employee_added', 'Employee Added'), ('department_added', 'Department Added'),
                    ('leave_request', 'Leave Request'), ('leave_approved', 'Leave Approved'),
                    ('leave_rejected', 'Leave Rejected'), ('attendance_request', 'Attendance Request'),
                    ('attendance_approved', 'Attendance Approved'),
                    ('payroll_generated', 'Payroll Generated'),
                    ('review_created', 'Performance Review'),
                    ('system_alert', 'System Alert'), ('general', 'General'),
                ], default='general', max_length=30)),
                ('related_id', models.PositiveIntegerField(blank=True, null=True)),
                ('action_url', models.CharField(blank=True, max_length=300)),
                ('action_label', models.CharField(blank=True, default='View', max_length=50)),
                ('is_read', models.BooleanField(default=False)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('user', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE,
                    related_name='notifications', to='auth.user')),
            ],
            options={'ordering': ['-created_at'], 'verbose_name': 'Notification'},
        ),
    ]
