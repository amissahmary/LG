from datetime import date
from decimal import Decimal
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Sum
from django.shortcuts import render, get_object_or_404, redirect
from django.utils import timezone
from accounts.decorators import role_required
from .forms import TransactionForm, CategoryForm
from .models import Category, Transaction

FINANCE_ROLES = ('Finance', 'Pastor', 'Admin')

def _month_range(year, month):
    start = date(year, month, 1)
    end = date(year + (month == 12), (month % 12) + 1, 1)
    return start, end

def _selected_period(request):
    """Reads ?month=YYYY-MM. Returns (label_value, start, end) or (value, None, None) for all time."""
    value = request.GET.get('month', '')
    try:
        year, month = (int(x) for x in value.split('-'))
        start, end = _month_range(year, month)
        return value, start, end
    except (ValueError, TypeError):
        return '', None, None

def _totals(qs):
    income = qs.filter(kind='income').aggregate(t=Sum('amount'))['t'] or Decimal('0')
    expense = qs.filter(kind='expense').aggregate(t=Sum('amount'))['t'] or Decimal('0')
    return income, expense, income - expense

@role_required(*FINANCE_ROLES)
def finance_home(request):
    month_value, start, end = _selected_period(request)
    kind = request.GET.get('kind', '')
    category_id = request.GET.get('category', '')

    transactions = Transaction.objects.select_related('category', 'recorded_by')
    if start:
        transactions = transactions.filter(date__gte=start, date__lt=end)
    if kind in ('income', 'expense'):
        transactions = transactions.filter(kind=kind)
    if category_id.isdigit():
        transactions = transactions.filter(category_id=category_id)

    income, expense, balance = _totals(transactions)

    params = request.GET.copy()
    params.pop('page', None)
    page = Paginator(transactions, 25).get_page(request.GET.get('page'))
    return render(request, 'finance/finance_home.html', {
        'page': page, 'income': income, 'expense': expense, 'balance': balance,
        'month': month_value, 'kind': kind, 'category_id': category_id,
        'categories': Category.objects.all(),
        'querystring': params.urlencode(),
    })

@role_required(*FINANCE_ROLES)
def transaction_create(request):
    initial = {'kind': request.GET.get('kind', 'income')}
    form = TransactionForm(request.POST or None, initial=initial)
    if form.is_valid():
        tx = form.save(commit=False)
        tx.recorded_by = request.user
        tx.save()
        messages.success(request, 'Transaction recorded.')
        return redirect('finance_home')
    return render(request, 'members/member_form.html', {'form': form, 'title': 'Record transaction'})

@role_required(*FINANCE_ROLES)
def transaction_update(request, pk):
    tx = get_object_or_404(Transaction, pk=pk)
    form = TransactionForm(request.POST or None, instance=tx)
    if form.is_valid():
        form.save()
        messages.success(request, 'Transaction updated.')
        return redirect('finance_home')
    return render(request, 'members/member_form.html', {'form': form, 'title': 'Edit transaction'})

@role_required('Admin', 'Pastor')
def transaction_delete(request, pk):
    tx = get_object_or_404(Transaction, pk=pk)
    if request.method == 'POST':
        tx.delete()
        messages.success(request, 'Transaction deleted.')
        return redirect('finance_home')
    return render(request, 'confirm_delete.html', {
        'title': 'Delete this transaction?',
        'message': f'{tx.get_kind_display()} of {tx.amount} on {tx.date}. This cannot be undone.',
    })

@role_required(*FINANCE_ROLES)
def category_list(request):
    return render(request, 'finance/category_list.html', {'categories': Category.objects.all()})

@role_required(*FINANCE_ROLES)
def category_create(request):
    form = CategoryForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, 'Category added.')
        return redirect('category_list')
    return render(request, 'members/member_form.html', {'form': form, 'title': 'New category'})

@role_required(*FINANCE_ROLES)
def category_update(request, pk):
    category = get_object_or_404(Category, pk=pk)
    form = CategoryForm(request.POST or None, instance=category)
    if form.is_valid():
        form.save()
        messages.success(request, 'Category updated.')
        return redirect('category_list')
    return render(request, 'members/member_form.html', {'form': form, 'title': f'Edit {category.name}'})