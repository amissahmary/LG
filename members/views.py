from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import render, get_object_or_404, redirect
from accounts.decorators import role_required
from .forms import MemberForm
from .models import Member

VIEW_ROLES = ('Admin', 'Pastor', 'Secretary', 'Department Leader')
EDIT_ROLES = ('Admin', 'Pastor', 'Secretary')
DELETE_ROLES = ('Admin', 'Pastor')

@role_required(*VIEW_ROLES)
def member_list(request):
    members = Member.objects.all()
    q = request.GET.get('q', '').strip()
    status = request.GET.get('status', '')
    gender = request.GET.get('gender', '')
    if q:
        members = members.filter(
            Q(first_name__icontains=q) | Q(last_name__icontains=q) |
            Q(phone__icontains=q) | Q(email__icontains=q))
    if status:
        members = members.filter(status=status)
    if gender:
        members = members.filter(gender=gender)

    page = Paginator(members, 20).get_page(request.GET.get('page'))
    params = request.GET.copy()
    params.pop('page', None)
    return render(request, 'members/member_list.html', {
        'page': page, 'q': q, 'status': status, 'gender': gender,
        'querystring': params.urlencode(),
        'status_choices': Member.STATUS_CHOICES,
    })

@role_required(*VIEW_ROLES)
def member_detail(request, pk):
    return render(request, 'members/member_detail.html',
                  {'member': get_object_or_404(Member, pk=pk)})

@role_required(*EDIT_ROLES)
def member_create(request):
    form = MemberForm(request.POST or None)
    if form.is_valid():
        member = form.save()
        messages.success(request, f'{member} registered.')
        return redirect('member_detail', pk=member.pk)
    return render(request, 'members/member_form.html', {'form': form, 'title': 'Register member'})

@role_required(*EDIT_ROLES)
def member_update(request, pk):
    member = get_object_or_404(Member, pk=pk)
    form = MemberForm(request.POST or None, instance=member)
    if form.is_valid():
        form.save()
        messages.success(request, 'Profile updated.')
        return redirect('member_detail', pk=member.pk)
    return render(request, 'members/member_form.html', {'form': form, 'title': f'Edit {member}'})

@role_required(*DELETE_ROLES)
def member_delete(request, pk):
    member = get_object_or_404(Member, pk=pk)
    if request.method == 'POST':
        member.delete()
        messages.success(request, 'Member deleted.')
        return redirect('member_list')
    return render(request, 'members/member_confirm_delete.html', {'member': member})