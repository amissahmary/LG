from django import forms
from .models import Department, Membership

class DepartmentForm(forms.ModelForm):
    class Meta:
        model = Department
        fields = ['name', 'parent', 'description', 'is_active']
        widgets = {'description': forms.Textarea(attrs={'rows': 3})}
        labels = {'parent': 'Parent department (leave empty for a main department)'}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Only main departments can be parents, and never the department itself
        qs = Department.objects.filter(parent__isnull=True)
        if self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)
        self.fields['parent'].queryset = qs

class AddMemberForm(forms.ModelForm):
    class Meta:
        model = Membership
        fields = ['member', 'role']

    def __init__(self, *args, department=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.department = department
        if department:
            already_in = department.memberships.values_list('member_id', flat=True)
            self.fields['member'].queryset = (
                self.fields['member'].queryset.exclude(pk__in=already_in))

class RoleForm(forms.ModelForm):
    class Meta:
        model = Membership
        fields = ['role']