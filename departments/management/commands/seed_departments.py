from django.core.management.base import BaseCommand
from departments.models import Department

STRUCTURE = {
    'Poetry': [],
    'Drama': [],
    'Dance': ['Prophetic Praise Dance', 'Afro Dancers'],
}

class Command(BaseCommand):
    help = 'Creates the ministry departments and sub-departments'

    def handle(self, *args, **options):
        for name, subs in STRUCTURE.items():
            parent, _ = Department.objects.get_or_create(name=name)
            self.stdout.write(f'Department: {name}')
            for sub in subs:
                Department.objects.get_or_create(name=sub, defaults={'parent': parent})
                self.stdout.write(f'   Sub-department: {sub}')