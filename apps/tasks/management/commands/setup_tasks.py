"""
Management command to seed default Task configuration data.
Run: python manage.py setup_tasks
"""
from django.core.management.base import BaseCommand
from apps.tasks.models import TaskType, Priority, Severity, TaskState


class Command(BaseCommand):
    help = 'Seeds default task types, priorities, severities and states'

    def handle(self, *args, **kwargs):
        self.stdout.write('⚙️  Setting up default task configuration...\n')

        # Task Types
        types = ['Incident', 'Bug', 'Task', 'Request', 'Change', 'Problem']
        for name in types:
            obj, created = TaskType.objects.get_or_create(name=name)
            if created:
                self.stdout.write(f'  ✓ Task Type: {name}')

        # Priorities
        priorities = [
            ('Low', 1),
            ('Medium', 2),
            ('High', 3),
            ('Critical', 4),
        ]
        for name, level in priorities:
            obj, created = Priority.objects.get_or_create(
                name=name, defaults={'level': level}
            )
            if created:
                self.stdout.write(f'  ✓ Priority: {name} (level {level})')

        # Severities
        severities = ['Minor', 'Moderate', 'Major', 'Critical']
        for name in severities:
            obj, created = Severity.objects.get_or_create(name=name)
            if created:
                self.stdout.write(f'  ✓ Severity: {name}')

        # Task States
        states = [
            ('Open', 0, False),
            ('In Progress', 1, False),
            ('Waiting', 2, False),
            ('On Hold', 3, False),
            ('Resolved', 4, True),
            ('Closed', 5, True),
        ]
        for name, order, is_closed in states:
            obj, created = TaskState.objects.get_or_create(
                name=name,
                defaults={'order': order, 'is_closed': is_closed}
            )
            if created:
                self.stdout.write(f'  ✓ State: {name}')

        self.stdout.write(self.style.SUCCESS('\n✅ Task configuration ready!\n'))
        self.stdout.write('Now run: python manage.py runserver')
