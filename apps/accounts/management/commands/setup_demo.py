"""
Management command to setup demo data for HRMS
Run: python manage.py setup_demo
"""
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from apps.accounts.models import UserProfile
from apps.employees.models import Employee, Department
from apps.attendance.models import Attendance
from datetime import date, time, timedelta
import random


class Command(BaseCommand):
    help = 'Creates demo data for HRMS (admin, supervisors, employees, departments)'

    def handle(self, *args, **kwargs):
        self.stdout.write('🚀 Setting up HRMS demo data...\n')

        # Create departments
        dept_names = ['Engineering', 'Human Resources', 'Finance', 'Marketing', 'Operations', 'Sales']
        departments = {}
        for name in dept_names:
            dept, created = Department.objects.get_or_create(name=name, defaults={'description': f'{name} Department'})
            departments[name] = dept
            if created:
                self.stdout.write(f'  ✓ Department: {name}')

        # Create admin user
        if not User.objects.filter(username='admin').exists():
            admin = User.objects.create_superuser('admin', 'admin@hrms.com', 'admin123')
            admin.first_name = 'System'
            admin.last_name = 'Admin'
            admin.save()
            UserProfile.objects.create(user=admin, role='admin')
            self.stdout.write('  ✓ Admin user: admin / admin123')

        # Create supervisor
        if not User.objects.filter(username='suraj').exists():
            sup_user = User.objects.create_user('suraj', 'suraj@hrms.com', 'suraj123')
            sup_user.first_name = 'Suraj'
            sup_user.last_name = 'Kumar'
            sup_user.save()
            UserProfile.objects.create(user=sup_user, role='supervisor')
            sup_emp = Employee.objects.create(
                user=sup_user,
                employee_id='EMP001',
                first_name='Suraj',
                last_name='Kumar',
                employee_email='suraj@hrms.com',
                department=departments['Engineering'],
                role='Team Lead',
                business_title='Engineering Manager',
                location='Bengaluru',
                date_of_joining=date(2020, 1, 15),
                gender='male',
                nationality='Indian',
            )
            self.stdout.write('  ✓ Supervisor: suraj / suraj123')
        else:
            sup_emp = Employee.objects.filter(user__username='suraj').first()

        # Create employee
        if not User.objects.filter(username='afsar').exists():
            emp_user = User.objects.create_user('afsar', 'afsar@hrms.com', 'afsar123')
            emp_user.first_name = 'Afsar'
            emp_user.last_name = 'Khan'
            emp_user.save()
            UserProfile.objects.create(user=emp_user, role='employee')
            employee = Employee.objects.create(
                user=emp_user,
                employee_id='EMP002',
                first_name='Afsar',
                last_name='Khan',
                employee_email='afsar@hrms.com',
                department=departments['Engineering'],
                supervisor=sup_emp,
                role='Software Engineer',
                business_title='Software Engineer',
                location='Bengaluru',
                date_of_joining=date(2022, 6, 1),
                gender='male',
                nationality='Indian',
                blood_group='O+',
                marital_status='single',
            )
            self.stdout.write('  ✓ Employee: afsar / afsar123')

            # Create some attendance records
            today = date.today()
            for i in range(7):
                att_date = today - timedelta(days=i)
                if att_date.weekday() < 5:  # Weekdays only
                    status = random.choice(['approved', 'approved', 'approved', 'leave', 'absent'])
                    Attendance.objects.get_or_create(
                        employee=employee,
                        date=att_date,
                        defaults={
                            'login_time': time(9, 0),
                            'logout_time': time(17, 30),
                            'status': status,
                            'approved_by': sup_emp if status == 'approved' else None,
                        }
                    )
            self.stdout.write('  ✓ Sample attendance records created')

        self.stdout.write(self.style.SUCCESS('\n✅ Demo setup complete!\n'))
        self.stdout.write('Login credentials:')
        self.stdout.write('  Admin:      admin / admin123')
        self.stdout.write('  Supervisor: suraj / suraj123')
        self.stdout.write('  Employee:   afsar / afsar123\n')