from django.core.management.base import BaseCommand
from finance.models import Category

DEFAULTS = {
    'income': ['Tithes', 'Offerings', 'Donations', 'Pledges', 'Other income'],
    'expense': ['Rent and utilities', 'Equipment', 'Events', 'Welfare', 'Transport', 'Other expense'],
}

class Command(BaseCommand):
    help = 'Creates default income and expense categories'

    def handle(self, *args, **options):
        for kind, names in DEFAULTS.items():
            for name in names:
                _, created = Category.objects.get_or_create(name=name, kind=kind)
                self.stdout.write(f"{'Created' if created else 'Exists'}: {name} ({kind})")