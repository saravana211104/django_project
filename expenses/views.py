from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from django.http import HttpResponse
from .models import Expense
from .forms import ExpenseForm
from django.contrib.auth.forms import UserCreationForm
from django.contrib import messages
from django.contrib.auth.decorators import login_required
import calendar
from collections import defaultdict
from datetime import datetime,date
import datetime
import openpyxl
import json

def register_view(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Account created successfully!")
            return redirect('login')
    else:
        form = UserCreationForm()
    return render(request, 'expenses/register.html', {'form': form})

@login_required
def dashboard(request):
    user = request.user
    today = date.today()
    month = today.month
    year = today.year

    # Filter user's expenses
    expenses = Expense.objects.filter(user=user)

    # --- Summary Cards ---
    monthly_total = expenses.filter(date__year=year, date__month=month).aggregate(Sum('amount'))['amount__sum'] or 0
    overall_total = expenses.aggregate(Sum('amount'))['amount__sum'] or 0

    # --- Top Categories ---
    category_totals = expenses.values('category').annotate(total=Sum('amount')).order_by('-total')[:5]

    # --- Monthly Expenses Chart ---
    monthly_data = defaultdict(float)
    for exp in expenses.filter(date__year=year):
        monthly_data[exp.date.month] += float(exp.amount)

    month_labels = [calendar.month_abbr[i] for i in range(1, 13)]
    month_values = [monthly_data[i] for i in range(1, 13)]
    monthly_chart = json.dumps({'labels': month_labels, 'values': month_values})

    # --- Recent Expenses ---
    recent_expenses = expenses.order_by('-date')[:5]

    context = {
        'monthly_total': monthly_total,
        'overall_total': overall_total,
        'top_categories': category_totals,
        'monthly_data': monthly_chart,
        'recent_expenses': recent_expenses,
    }

    return render(request, 'expenses/dashboard.html', context)

@login_required
def expense_summary(request):
    user_expenses = Expense.objects.filter(user=request.user)

    # Overall total
    overall_total = user_expenses.aggregate(total=Sum('amount'))['total'] or 0

    # Monthly total
    now = datetime.now()
    monthly_total = user_expenses.filter(date__month=now.month, date__year=now.year)\
                                 .aggregate(total=Sum('amount'))['total'] or 0

    # Top categories
    top_categories = user_expenses.values('category')\
        .annotate(total=Sum('amount'))\
        .order_by('-total')[:5]

    # Monthly data for chart
    monthly_data = []
    labels = []
    for month in range(1, 13):
        total = user_expenses.filter(date__month=month, date__year=now.year)\
                             .aggregate(total=Sum('amount'))['total'] or 0
        monthly_data.append(total)
        labels.append(calendar.month_abbr[month])

    context = {
        'overall_total': overall_total,
        'monthly_total': monthly_total,
        'top_categories': top_categories,
        'monthly_data': monthly_data,
        'labels': labels,
    }
    return render(request, 'expenses/dashboard.html', context)


@login_required
def expense_list(request):
    expenses = Expense.objects.filter(user=request.user).order_by('-date')

    start = request.GET.get('start')
    end = request.GET.get('end')
    category = request.GET.get('category')

    if start and end:
        expenses = expenses.filter(date__range=[start, end])
    if category:
        expenses = expenses.filter(category__icontains=category)

    return render(request, 'expenses/expense_list.html', {'expenses': expenses})


@login_required
def expense_add(request):
    if request.method == 'POST':
        form = ExpenseForm(request.POST)
        if form.is_valid():
            expense = form.save(commit=False)
            expense.user = request.user
            expense.save()
            return redirect('dashboard')  # Go back to dashboard after adding
    else:
        form = ExpenseForm()
    return render(request, 'expenses/expense_add.html', {'form': form})

@login_required
def expense_update(request, pk):
    expense = Expense.objects.get(pk=pk, user=request.user)

    if request.method == 'POST':
        form = ExpenseForm(request.POST, instance=expense)
        if form.is_valid():
            form.save()
            return redirect('dashboard')
    else:
        form = ExpenseForm(instance=expense)

    return render(request, 'expenses/expense_update.html', {'form': form})


@login_required
def expense_delete(request, pk):
    expense = Expense.objects.get(pk=pk, user=request.user)
    if request.method == 'POST':
        expense.delete()
        return redirect('dashboard')
    return render(request, 'expenses/expense_delete.html', {'expense': expense})


@login_required
def export_expenses_excel(request):
    expenses = Expense.objects.filter(user=request.user).order_by('-date')

    workbook = openpyxl.Workbook()
    sheet = workbook.active
    sheet.title = 'Expenses'

    # Headers
    sheet.append(['Date', 'Category', 'Description', 'Amount', 'Notes', 'Payment Mode', 'Location', 'Merchant Name'])

    # Data
    for exp in expenses:
        sheet.append([
            exp.date.strftime('%Y-%m-%d'),
            exp.category,
            exp.description or '',
            float(exp.amount),
            exp.notes or '',
            exp.payment_mode or '',
            exp.location or '',
            exp.merchant_name or ''
        ])

    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = 'attachment; filename=expenses.xlsx'
    workbook.save(response)
    return response