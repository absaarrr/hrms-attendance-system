from django.db import migrations, models
import django.core.validators
import django.db.models.deletion


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ('employees', '0001_initial'),
        ('auth', '0012_alter_user_first_name_max_length'),
    ]

    operations = [
        migrations.CreateModel(
            name='PayrollRecord',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('month', models.PositiveSmallIntegerField(choices=[
                    (1,'January'),(2,'February'),(3,'March'),(4,'April'),
                    (5,'May'),(6,'June'),(7,'July'),(8,'August'),
                    (9,'September'),(10,'October'),(11,'November'),(12,'December')])),
                ('year', models.PositiveIntegerField()),
                ('basic_salary', models.DecimalField(decimal_places=2, default=0, max_digits=12,
                    validators=[django.core.validators.MinValueValidator(0)])),
                ('hra', models.DecimalField(decimal_places=2, default=0, max_digits=12,
                    validators=[django.core.validators.MinValueValidator(0)], verbose_name='HRA')),
                ('transport_allowance', models.DecimalField(decimal_places=2, default=0, max_digits=12,
                    validators=[django.core.validators.MinValueValidator(0)])),
                ('other_allowances', models.DecimalField(decimal_places=2, default=0, max_digits=12,
                    validators=[django.core.validators.MinValueValidator(0)])),
                ('bonus', models.DecimalField(decimal_places=2, default=0, max_digits=12,
                    validators=[django.core.validators.MinValueValidator(0)])),
                ('pf_deduction', models.DecimalField(decimal_places=2, default=0, max_digits=12,
                    validators=[django.core.validators.MinValueValidator(0)], verbose_name='PF Deduction')),
                ('tax_deduction', models.DecimalField(decimal_places=2, default=0, max_digits=12,
                    validators=[django.core.validators.MinValueValidator(0)], verbose_name='Tax (TDS)')),
                ('other_deductions', models.DecimalField(decimal_places=2, default=0, max_digits=12,
                    validators=[django.core.validators.MinValueValidator(0)])),
                ('gross_salary', models.DecimalField(decimal_places=2, default=0, max_digits=12)),
                ('total_deductions', models.DecimalField(decimal_places=2, default=0, max_digits=12)),
                ('net_salary', models.DecimalField(decimal_places=2, default=0, max_digits=12)),
                ('days_worked', models.PositiveIntegerField(default=0)),
                ('notes', models.TextField(blank=True)),
                ('status', models.CharField(choices=[('draft','Draft'),('generated','Generated'),('paid','Paid')],
                    default='draft', max_length=20)),
                ('paid_on', models.DateField(blank=True, null=True)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('employee', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE,
                    related_name='payroll_records', to='employees.employee')),
                ('generated_by', models.ForeignKey(blank=True, null=True,
                    on_delete=django.db.models.deletion.SET_NULL,
                    related_name='generated_payrolls', to='auth.user')),
            ],
            options={'ordering': ['-year', '-month', 'employee'], 'verbose_name': 'Payroll Record'},
        ),
        migrations.AddConstraint(
            model_name='payrollrecord',
            constraint=models.UniqueConstraint(
                fields=['employee', 'month', 'year'], name='unique_payroll_record')),
    ]
