from django.conf import settings
from django.db import models
from django.db.models import Q
from django.utils import timezone
from departments.models import Department

class Announcement(models.Model):
    title = models.CharField(max_length=200)
    body = models.TextField()
    department = models.ForeignKey(
        Department, null=True, blank=True, on_delete=models.SET_NULL,
        related_name='announcements',
        help_text='Optional. Leave empty for a ministry-wide announcement.')
    is_published = models.BooleanField(default=True)
    expires_on = models.DateField(null=True, blank=True,
                                  help_text='Optional. Hidden after this date.')
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True,
                                   on_delete=models.SET_NULL, related_name='+')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title

    def is_expired(self):
        return bool(self.expires_on and self.expires_on < timezone.localdate())

    @classmethod
    def visible(cls):
        """Announcements that regular users should see."""
        today = timezone.localdate()
        return (cls.objects.filter(is_published=True)
                .filter(Q(expires_on__isnull=True) | Q(expires_on__gte=today))
                .select_related('department', 'created_by'))