from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Count
from django.shortcuts import render, get_object_or_404, redirect
from django.utils import timezone
from accounts.decorators import role_required
from departments.models import Department
from .forms import EventForm
from .models import Event, Attendance

MANAGE_ROLES = ('Admin', 'Pastor', 'Secretary')
ATTENDANCE_ROLES = ('Admin', 'Pastor', 'Secretary', 'Department Leader')

@login_required
def event_list(request):
    today = timezone.localdate()
    when = request.GET.get('when', 'upcoming')
    events = Event.objects.select_related('department')
    if when == 'past':
        events = events.filter(date__lt=today)
    else:
        when = 'upcoming'
        events = events.filter(date__gte=today).order_by('date', 'start_time')
    page = Paginator(events, 20).get_page(request.GET.get('page'))
    return render(request, 'events/event_list.html', {'page': page, 'when': when})

@login_required
def event_detail(request, pk):
    event = get_object_or_404(Event.objects.select_related('department'), pk=pk)
    attendees = event.attendances.select_related('member')
    return render(request, 'events/event_detail.html', {
        'event': event,
        'attendees': attendees,
        'present_count': attendees.count(),
    })

@role_required(*MANAGE_ROLES)
def event_create(request):
    form = EventForm(request.POST or None)
    if form.is_valid():
        event = form.save()
        messages.success(request, f'{event.title} scheduled.')
        return redirect('event_detail', pk=event.pk)
    return render(request, 'members/member_form.html', {'form': form, 'title': 'Schedule event'})

@role_required(*MANAGE_ROLES)
def event_update(request, pk):
    event = get_object_or_404(Event, pk=pk)
    form = EventForm(request.POST or None, instance=event)
    if form.is_valid():
        form.save()
        messages.success(request, 'Event updated.')
        return redirect('event_detail', pk=event.pk)
    return render(request, 'members/member_form.html', {'form': form, 'title': f'Edit {event.title}'})

@role_required('Admin', 'Pastor')
def event_delete(request, pk):
    event = get_object_or_404(Event, pk=pk)
    if request.method == 'POST':
        event.delete()
        messages.success(request, 'Event deleted.')
        return redirect('event_list')
    return render(request, 'confirm_delete.html', {
        'title': f'Delete "{event.title}"?',
        'message': 'Its attendance records will be deleted too. This cannot be undone.',
        'cancel_url': 'event_list',
    })

@role_required(*ATTENDANCE_ROLES)
def take_attendance(request, pk):
    event = get_object_or_404(Event, pk=pk)
    members = event.expected_members()

    if request.method == 'POST':
        allowed = set(members.values_list('pk', flat=True))
        present = {int(i) for i in request.POST.getlist('present') if i.isdigit()} & allowed
        with transaction.atomic():
            event.attendances.filter(member_id__in=allowed).delete()
            Attendance.objects.bulk_create(
                [Attendance(event=event, member_id=m) for m in present])
        messages.success(request, f'Attendance saved: {len(present)} present.')
        return redirect('event_detail', pk=event.pk)

    present_ids = set(event.attendances.values_list('member_id', flat=True))
    return render(request, 'events/take_attendance.html', {
        'event': event, 'members': members, 'present_ids': present_ids,
    })

@role_required(*ATTENDANCE_ROLES)
def attendance_history(request):
    today = timezone.localdate()
    events = (Event.objects.filter(date__lte=today)
              .select_related('department')
              .annotate(present=Count('attendances')))
    department_id = request.GET.get('department', '')
    if department_id.isdigit():
        events = events.filter(department_id=department_id)
    page = Paginator(events, 20).get_page(request.GET.get('page'))
    return render(request, 'events/attendance_history.html', {
        'page': page,
        'departments': Department.objects.order_by('name'),
        'department_id': department_id,
    })