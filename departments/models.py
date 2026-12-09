from django.core.exceptions import ValidationError
from django.db import models
from members.models import Member

class Department(models.Model):
    name = models.CharField(max_length=100, unique=True)
    parent = models.ForeignKey(
        'self', null=True, blank=True, on_delete=models.PROTECT,
        related_name='subdepartments')
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name

    def full_name(self):
        return f'{self.parent.name} › {self.name}' if self.parent else self.name

    def leaders(self):
        return self.memberships.filter(role='leader').select_related('member')

    def clean(self):
        if self.parent_id:
            if self.parent_id == self.pk:
                raise ValidationError({'parent': 'A department cannot be its own parent.'})
            if self.parent.parent_id:
                raise ValidationError({'parent': 'Sub-departments cannot have their own sub-departments.'})
            if self.pk and self.subdepartments.exists():
                raise ValidationError({'parent': 'This department has sub-departments, so it cannot become one itself.'})

class Membership(models.Model):
    ROLE_CHOICES = [('leader', 'Leader'), ('worker', 'Worker'), ('member', 'Member')]

    department = models.ForeignKey(Department, on_delete=models.CASCADE, related_name='memberships')
    member = models.ForeignKey(Member, on_delete=models.CASCADE, related_name='memberships')
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='member')
    date_joined = models.DateField(auto_now_add=True)

    class Meta:
        unique_together = ('department', 'member')
        ordering = ['role', 'member__last_name']

    def __str__(self):
        return f'{self.member} - {self.department} ({self.get_role_display()})'