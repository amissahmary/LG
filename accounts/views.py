from django.contrib import messages
from django.contrib.auth import get_user_model
from django.shortcuts import render, redirect, get_object_or_404
from .decorators import role_required
from .forms import UserCreateForm, UserEditForm

User = get_user_model()

@role_required('Admin')
def user_list(request):
    users = User.objects.prefetch_related('groups').order_by('username')
    return render(request, 'accounts/user_list.html', {'users': users})

@role_required('Admin')
def user_create(request):
    form = UserCreateForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, 'User created.')
        return redirect('user_list')
    return render(request, 'members/member_form.html', {'form': form, 'title': 'Create user'})

@role_required('Admin')
def user_edit(request, pk):
    target = get_object_or_404(User, pk=pk)
    form = UserEditForm(request.POST or None, instance=target)
    if form.is_valid():
        form.save()
        messages.success(request, 'User updated.')
        return redirect('user_list')
    return render(request, 'members/member_form.html',
                  {'form': form, 'title': f'Edit {target.username}'})