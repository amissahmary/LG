import csv
from datetime import date
from django.db.models import Count, Q, Sum
from django.http import HttpResponse
from django.shortcuts import render
from django.utils import timezone
from accounts.decorators import role_required
from departments.models import Department
from events.models import Event
from finance.models import Transaction
from members.models import Member

REPORT_ROLES = ('Admin', 'Pastor', 'Secretary', 'Department Leader')
FINANCE_ROLES = ('Finance', 'Pastor', 'Admin')

def _parse_date(value, default):
    try:
        return date.fromisoformat(value)
    except (ValueError, TypeError):
        return default

def _csv_response(filename, header, rows):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    writer = csv.writer(response)
    writer.writerow(header)
    writer.writerows(rows)
    return response

@role_required(*REPORT_ROLES)
def reports_home(request):
    return render(request, 'reports/reports_home.html')

@role_required(*REPORT_ROLES)
def membership_report(request):
    members = Member.objects.all()
    by_status = {label: members.filter(status=value).count()
                 for value, label in Member.STATUS_CHOICES}
    by_gender = {label: members.filter(gender=value).count()
                 for value, label in Member.GENDER_CHOICES}
    departments = (Department.objects.annotate(people=Count('memberships'))
                   .order_by('parent__name', 'name'))

    if request.GET.get('format') == 'csv':
        rows = [(m.full_name(), m.get_gender_display(), m.date_of_birth or '',
                 m.phone, m.email, m.get_status_display(), m.date_joined,
                 '; '.join(ms.department.full_name() for ms in m.memberships.all()))
                for m in members.prefetch_related('memberships__department__parent')]
        return _csv_response('membership.csv',
            ['Name', 'Gender', 'Date of birth', 'Phone', 'Email', 'Status', 'Joined', 'Departments'],
            rows)

    return render(request, 'reports/membership_report.html', {
        'total': members.count(), 'by_status': by_status,
        'by_gender': by_gender, 'departments': departments,
    })

@role_required(*REPORT_ROLES)
def attendance_report(request):
    today = timezone.localdate()
    start = _parse_date(request.GET.get('start'), today.replace(day=1))
    end = _parse_date(request.GET.get('end'), today)

    events = (Event.objects.filter(date__range=(start, end))
              .select_related('department')
              .annotate(present=Count('attendances'))
              .order_by('date'))

    top = (Member.objects.filter(attendances__event__date__range=(start, end))
           .annotate(times=Count('attendances', filter=Q(attendances__event__date__range=(start, end))))
           .order_by('-times', 'last_name')[:10])

    if request.GET.get('format') == 'csv':
        rows = [(e.date, e.title, e.get_event_type_display(),
                 e.department.full_name() if e.department else 'Everyone', e.present)
                for e in events]
        return _csv_response('attendance.csv',
            ['Date', 'Event', 'Type', 'Department', 'Present'], rows)

    total_present = sum(e.present for e in events)
    average = round(total_present / len(events), 1) if events else 0
    return render(request, 'reports/attendance_report.html', {
        'events': events, 'top': top, 'start': start, 'end': end,
        'event_count': len(events), 'average': average,
    })

@role_required(*FINANCE_ROLES)
def finance_report(request):
    today = timezone.localdate()
    start = _parse_date(request.GET.get('start'), today.replace(month=1, day=1))
    end = _parse_date(request.GET.get('end'), today)

    qs = Transaction.objects.filter(date__range=(start, end))
    by_category = (qs.values('category__name', 'kind')
                   .annotate(total=Sum('amount')).order_by('kind', '-total'))
    income = qs.filter(kind='income').aggregate(t=Sum('amount'))['t'] or 0
    expense = qs.filter(kind='expense').aggregate(t=Sum('amount'))['t'] or 0

    if request.GET.get('format') == 'csv':
        rows = [(r['kind'], r['category__name'], r['total']) for r in by_category]
        rows.append(('TOTAL INCOME', '', income))
        rows.append(('TOTAL EXPENSE', '', expense))
        rows.append(('BALANCE', '', income - expense))
        return _csv_response('finance_summary.csv', ['Type', 'Category', 'Total'], rows)

    return render(request, 'reports/finance_report.html', {
        'by_category': by_category, 'income': income, 'expense': expense,
        'balance': income - expense, 'start': start, 'end': end,
    })