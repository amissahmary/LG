from django.db import models
from django.utils import timezone
from departments.models import Department
from members.models import Member

class Event(models.Model):
    TYPE_CHOICES = [
        ('service', 'Service'), ('meeting', 'Meeting'), ('rehearsal', 'Rehearsal'),
        ('outreach', 'Outreach'), ('other', 'Other'),
    ]
    title = models.CharField(max_length=200)
    event_type = models.CharField(max_length=10, choices=TYPE_CHOICES, default='service')
    description = models.TextField(blank=True)
    date = models.DateField()
    start_time = models.TimeField(null=True, blank=True)
    end_time = models.TimeField(null=True, blank=True)
    location = models.CharField(max_length=200, blank=True)
    department = models.ForeignKey(
        Department, null=True, blank=True, on_delete=models.SET_NULL,
        related_name='events',
        help_text='Leave empty for a ministry-wide event.')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date', '-start_time']

    def __str__(self):
        return f'{self.title} ({self.date})'

    def is_upcoming(self):
        return self.date >= timezone.localdate()

    def expected_members(self):
        """Who should appear on the attendance sheet for this event."""
        if self.department:
            ids = [self.department.pk] + list(
                self.department.subdepartments.values_list('pk', flat=True))
            return Member.objects.filter(memberships__department_id__in=ids).distinct()
        return Member.objects.exclude(status='inactive')

class Attendance(models.Model):
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name='attendances')
    member = models.ForeignKey(Member, on_delete=models.CASCADE, related_name='attendances')
    recorded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('event', 'member')
        ordering = ['-event__date', 'member__last_name']

    def __str__(self):
        return f'{self.member} @ {self.event}'