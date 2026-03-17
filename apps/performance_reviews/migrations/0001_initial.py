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
            name='PerformanceReview',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('period_type', models.CharField(choices=[
                    ('weekly','Weekly'),('monthly','Monthly'),('quarterly','Quarterly'),
                    ('yearly','Yearly'),('custom','Custom Range')],
                    default='monthly', max_length=20)),
                ('period_start', models.DateField()),
                ('period_end',   models.DateField()),
                ('total_tasks_completed', models.PositiveIntegerField(default=0)),
                ('total_tasks_assigned',  models.PositiveIntegerField(default=0)),
                ('total_hours_worked',    models.DecimalField(decimal_places=1, default=0, max_digits=8)),
                ('attendance_days',       models.PositiveIntegerField(default=0)),
                ('total_working_days',    models.PositiveIntegerField(default=0)),
                ('task_completion_score', models.DecimalField(decimal_places=1, default=0, max_digits=5)),
                ('attendance_score',      models.DecimalField(decimal_places=1, default=0, max_digits=5)),
                ('efficiency_score',      models.DecimalField(decimal_places=1, default=0, max_digits=5)),
                ('supervisor_rating',     models.PositiveSmallIntegerField(default=0,
                    validators=[django.core.validators.MinValueValidator(0),
                                django.core.validators.MaxValueValidator(10)])),
                ('overall_score',         models.DecimalField(decimal_places=1, default=0, max_digits=5)),
                ('strengths',    models.TextField(blank=True)),
                ('improvements', models.TextField(blank=True)),
                ('comments',     models.TextField(blank=True)),
                ('is_published', models.BooleanField(default=False)),
                ('created_at',   models.DateTimeField(auto_now_add=True)),
                ('updated_at',   models.DateTimeField(auto_now=True)),
                ('employee', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE,
                    related_name='performance_reviews', to='employees.employee')),
                ('reviewer', models.ForeignKey(blank=True, null=True,
                    on_delete=django.db.models.deletion.SET_NULL,
                    related_name='given_reviews', to='employees.employee')),
            ],
            options={'ordering': ['-period_end', 'employee'], 'verbose_name': 'Performance Review'},
        ),
    ]
