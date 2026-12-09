from django.contrib import messages
from django.shortcuts import render, get_object_or_404, redirect
from accounts.decorators import role_required
from .forms import DepartmentForm, AddMemberForm, RoleForm
from .models import Department, Membership

VIEW_ROLES = ('Admin', 'Pastor', 'Secretary', 'Department Leader')
MANAGE_ROLES = ('Admin', 'Pastor', 'Secretary')

@role_required(*VIEW_ROLES)
def department_list(request):
    departments = (Department.objects.filter(parent__isnull=True)
                   .prefetch_related('subdepartments', 'memberships'))
    return render(request, 'departments/department_list.html', {'departments': departments})

@role_required(*VIEW_ROLES)
def department_detail(request, pk):
    department = get_object_or_404(Department, pk=pk)
    return render(request, 'departments/department_detail.html', {
        'department': department,
        'memberships': department.memberships.select_related('member'),
        'subdepartments': department.subdepartments.all(),
    })

@role_required(*MANAGE_ROLES)
def department_create(request):
    initial = {}
    if request.GET.get('parent'):
        initial['parent'] = request.GET['parent']
    form = DepartmentForm(request.POST or None, initial=initial)
    if form.is_valid():
        department = form.save()
        messages.success(request, f'{department} created.')
        return redirect('department_detail', pk=department.pk)
    return render(request, 'members/member_form.html', {'form': form, 'title': 'Create department'})

@role_required(*MANAGE_ROLES)
def department_update(request, pk):
    department = get_object_or_404(Department, pk=pk)
    form = DepartmentForm(request.POST or None, instance=department)
    if form.is_valid():
        form.save()
        messages.success(request, 'Department updated.')
        return redirect('department_detail', pk=department.pk)
    return render(request, 'members/member_form.html', {'form': form, 'title': f'Edit {department}'})

@role_required('Admin', 'Pastor')
def department_delete(request, pk):
    department = get_object_or_404(Department, pk=pk)
    if department.subdepartments.exists():
        messages.error(request, 'Delete or move its sub-departments first.')
        return redirect('department_detail', pk=department.pk)
    if request.method == 'POST':
        department.delete()
        messages.success(request, 'Department deleted.')
        return redirect('department_list')
    return render(request, 'departments/department_confirm_delete.html', {'department': department})

@role_required(*MANAGE_ROLES)
def add_member(request, pk):
    department = get_object_or_404(Department, pk=pk)
    form = AddMemberForm(request.POST or None, department=department)
    if form.is_valid():
        membership = form.save(commit=False)
        membership.department = department
        membership.save()
        messages.success(request, f'{membership.member} added to {department}.')
        return redirect('department_detail', pk=department.pk)
    return render(request, 'members/member_form.html',
                  {'form': form, 'title': f'Add member to {department.full_name}'})

@role_required(*MANAGE_ROLES)
def change_role(request, pk):
    membership = get_object_or_404(Membership, pk=pk)
    form = RoleForm(request.POST or None, instance=membership)
    if form.is_valid():
        form.save()
        messages.success(request, 'Role updated.')
        return redirect('department_detail', pk=membership.department.pk)
    return render(request, 'members/member_form.html',
                  {'form': form, 'title': f'Change role: {membership.member}'})

@role_required(*MANAGE_ROLES)
def remove_member(request, pk):
    membership = get_object_or_404(Membership, pk=pk)
    department_pk = membership.department.pk
    if request.method == 'POST':
        membership.delete()
        messages.success(request, 'Member removed from department.')
    return redirect('department_detail', pk=department_pk)