from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.utils import timezone
from accounts.decorators import role_required
from announcements.models import Announcement
from departments.models import Department
from events.models import Event
from members.models import Member
from datetime import date
from django.db.models import Sum
from finance.models import Transaction

STAFF = ['Admin', 'Pastor', 'Secretary', 'Department Leader']

def user_roles(request):
    roles = set(request.user.groups.values_list('name', flat=True))
    if request.user.is_superuser:
        roles.add('Admin')
    return roles

@login_required
def home(request):
    User = get_user_model()
    today = timezone.localdate()
    upcoming = Event.objects.filter(date__gte=today).order_by('date', 'start_time')

    stats = [
        {'label': 'Total members',  'value': Member.objects.count(),
         'url': 'member_list', 'roles': STAFF},
        {'label': 'Active members', 'value': Member.objects.filter(status='active').count(),
         'url': 'member_list', 'query': '?status=active', 'roles': STAFF},
        {'label': 'Visitors',       'value': Member.objects.filter(status='visitor').count(),
         'url': 'member_list', 'query': '?status=visitor', 'roles': STAFF},
        {'label': 'Departments',    'value': Department.objects.filter(is_active=True).count(),
         'url': 'department_list', 'roles': STAFF},
        {'label': 'Upcoming events', 'value': upcoming.count(), 'url': 'event_list'},
        {'label': 'System users',   'value': User.objects.filter(is_active=True).count(),
         'url': 'user_list', 'roles': ['Admin']},
         {'label': 'Income this month','value': Transaction.objects.filter(kind='income', date__gte=today.replace(day=1), date__lte=today).aggregate(t=Sum('amount'))['t'] or 0},
        {'url': 'finance_home', 'roles': ['Finance', 'Pastor', 'Admin']},
    ]
    
    mine = user_roles(request)
    stats = [s for s in stats if not s.get('roles') or set(s['roles']) & mine]

    return render(request, 'dashboard/home.html', {
        'stats': stats,
        'upcoming_events': upcoming.select_related('department')[:5],
        'announcements': Announcement.visible()[:3],
    })
