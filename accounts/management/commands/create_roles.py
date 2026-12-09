from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group

ROLES = ['Admin', 'Pastor', 'Secretary', 'Finance', 'Department Leader']

class Command(BaseCommand):
    help = 'Creates the default ministry roles (groups)'

    def handle(self, *args, **options):
        for name in ROLES:
            group, created = Group.objects.get_or_create(name=name)
            status = 'Created' if created else 'Already exists'
            self.stdout.write(f'{status}: {name}')