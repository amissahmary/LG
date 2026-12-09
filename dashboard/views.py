from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from django.shortcuts import render
from django.utils import timezone

from announcements.models import Announcement
from departments.models import Department
from events.models import Event
from finance.models import Transaction
from members.models import Member

STAFF = ['Admin', 'Pastor', 'Secretary', 'Department Leader']
FINANCE = ['Finance', 'Pastor', 'Admin']


def get_roles(request):
    roles = set(request.user.groups.values_list('name', flat=True))
    if request.user.is_superuser:
        roles.add('Admin')
    return roles


def card(label, value, url, roles=None, query=''):
    return {
        'label': label,
        'value': value,
        'url': url,
        'roles': roles,
        'query': query,
    }


@login_required
def home(request):
    User = get_user_model()
    today = timezone.localdate()
    upcoming = Event.objects.filter(date__gte=today)

    income_qs = Transaction.objects.filter(
        kind='income',
        date__gte=today.replace(day=1),
        date__lte=today,
    )
    income_total = income_qs.aggregate(t=Sum('amount'))['t'] or 0

    cards = [
        card('Total members', Member.objects.count(),
             'member_list', STAFF),
        card('Active members', Member.objects.filter(status='active').count(),
             'member_list', STAFF, '?status=active'),
        card('Visitors', Member.objects.filter(status='visitor').count(),
             'member_list', STAFF, '?status=visitor'),
        card('Departments', Department.objects.filter(is_active=True).count(),
             'department_list', STAFF),
        card('Upcoming events', upcoming.count(), 'event_list'),
        card('Income this month', income_total, 'finance_home', FINANCE),
        card('System users', User.objects.filter(is_active=True).count(),
             'user_list', ['Admin']),
    ]

    mine = get_roles(request)
    stats = [c for c in cards if not c['roles'] or set(c['roles']) & mine]

    return render(request, 'dashboard/home.html', {
        'stats': stats,
        'upcoming_events': (upcoming.select_related('department')
                            .order_by('date', 'start_time')[:5]),
        'announcements': Announcement.visible()[:3],
    })