from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404, redirect
from accounts.decorators import role_required
from .forms import AnnouncementForm
from .models import Announcement

MANAGE_ROLES = ('Admin', 'Pastor', 'Secretary')

@login_required
def announcement_list(request):
    user = request.user
    is_manager = user.is_superuser or user.groups.filter(name__in=MANAGE_ROLES).exists()
    if is_manager:
        announcements = Announcement.objects.select_related('department', 'created_by')
    else:
        announcements = Announcement.visible()
    return render(request, 'announcements/announcement_list.html',
                  {'announcements': announcements})

@role_required(*MANAGE_ROLES)
def announcement_create(request):
    form = AnnouncementForm(request.POST or None)
    if form.is_valid():
        announcement = form.save(commit=False)
        announcement.created_by = request.user
        announcement.save()
        messages.success(request, 'Announcement published.')
        return redirect('announcement_list')
    return render(request, 'members/member_form.html',
                  {'form': form, 'title': 'New announcement'})

@role_required(*MANAGE_ROLES)
def announcement_update(request, pk):
    announcement = get_object_or_404(Announcement, pk=pk)
    form = AnnouncementForm(request.POST or None, instance=announcement)
    if form.is_valid():
        form.save()
        messages.success(request, 'Announcement updated.')
        return redirect('announcement_list')
    return render(request, 'members/member_form.html',
                  {'form': form, 'title': 'Edit announcement'})

@role_required(*MANAGE_ROLES)
def announcement_delete(request, pk):
    announcement = get_object_or_404(Announcement, pk=pk)
    if request.method == 'POST':
        announcement.delete()
        messages.success(request, 'Announcement deleted.')
        return redirect('announcement_list')
    return render(request, 'confirm_delete.html', {
        'title': f'Delete "{announcement.title}"?',
        'message': 'This cannot be undone.',
        'cancel_url': 'announcement_list',
    })