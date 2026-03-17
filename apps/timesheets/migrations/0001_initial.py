from django.db import migrations, models
import django.core.validators
import django.db.models.deletion


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ('employees', '0001_initial'),
    ]

    operations = [
        migrations.CreateModel(
            name='DailyTaskUpdate',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True,
                                           serialize=False, verbose_name='ID')),
                ('date',          models.DateField()),
                ('project_name',  models.CharField(max_length=200)),
                ('task_id',       models.CharField(blank=True, max_length=100,
                                                   help_text='Optional ticket/task ID e.g. TKT-001')),
                ('task_details',  models.TextField(help_text='What did you work on?')),
                ('hours_spent',   models.DecimalField(
                    decimal_places=1, max_digits=4,
                    validators=[django.core.validators.MinValueValidator(0.1),
                                django.core.validators.MaxValueValidator(24)],
                    help_text='Hours spent on this task')),
                ('progress_pct',  models.PositiveIntegerField(
                    default=0,
                    validators=[django.core.validators.MaxValueValidator(100)],
                    verbose_name='Progress %',
                    help_text='0–100')),
                ('status',        models.CharField(
                    choices=[('not_started', 'Not Started'), ('in_progress', 'In Progress'),
                             ('completed', 'Completed'), ('blocked', 'Blocked')],
                    default='in_progress', max_length=20)),
                ('work_type',     models.CharField(
                    choices=[('development', 'Development'), ('meeting', 'Meeting'),
                             ('documentation', 'Documentation'), ('research', 'Research'),
                             ('support', 'Support'), ('testing', 'Testing'),
                             ('deployment', 'Deployment'), ('other', 'Other')],
                    default='development', max_length=20)),
                ('created_at',    models.DateTimeField(auto_now_add=True)),
                ('updated_at',    models.DateTimeField(auto_now=True)),
                ('employee',      models.ForeignKey(
                    on_delete=django.db.models.deletion.CASCADE,
                    related_name='daily_tasks',
                    to='employees.employee')),
            ],
            options={
                'verbose_name': 'Daily Task Update',
                'verbose_name_plural': 'Daily Task Updates',
                'ordering': ['-date', 'employee'],
            },
        ),
        migrations.AddIndex(
            model_name='dailytaskupdate',
            index=models.Index(fields=['employee', 'date'], name='timesheets_emp_date_idx'),
        ),
        migrations.AddIndex(
            model_name='dailytaskupdate',
            index=models.Index(fields=['date'], name='timesheets_date_idx'),
        ),
        migrations.AddIndex(
            model_name='dailytaskupdate',
            index=models.Index(fields=['project_name'], name='timesheets_project_idx'),
        ),
    ]
