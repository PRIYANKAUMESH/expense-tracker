from django.utils import timezone
from django.shortcuts import render, redirect
from django.db.models import Sum
from django.utils import timezone
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from .models import Expense
from .forms import RegisterForm
from django.contrib.auth.decorators import login_required


@login_required
def expense_list(request):

    expenses = Expense.objects.filter(user=request.user)

    selected_category = request.GET.get("category")
    selected_month = request.GET.get("month")

    if selected_category:
        expenses = expenses.filter(category=selected_category)

    if selected_month:
        year, month = selected_month.split("-")

        expenses = expenses.filter(
            date__year=year,
            date__month=month
        )

    # Total for filtered expenses
    total_expenses = expenses.aggregate(
        total=Sum("amount")
    )["total"] or 0

    # Number of filtered expenses
    expense_count = expenses.count()

    # Category totals for filtered expenses
    category_expenses = (
        expenses
        .values("category")
        .annotate(total=Sum("amount"))
        .order_by("-total")
    )

    # This month's total
    today = timezone.now().date()

    monthly_expenses = Expense.objects.filter(
        user=request.user,
        date__year=today.year,
        date__month=today.month
    ).aggregate(
        total=Sum("amount")
    )["total"] or 0

    return render(
        request,
        "expenses/expense_list.html",
        {
            "expenses": expenses,
            "total_expenses": total_expenses,
            "expense_count": expense_count,
            "monthly_expenses": monthly_expenses,
            "category_expenses": category_expenses,
            "selected_category": selected_category,
            "selected_month": selected_month,
        }
    )












@login_required
def add_expense(request):
    if request.method == "POST":       # checks whether the user has submitted the form
        title = request.POST["title"]
        amount = request.POST["amount"]
        category = request.POST["category"]
        date = request.POST["date"]
        description = request.POST["description"]

        Expense.objects.create(
    user=request.user,
    title=title,
    amount=amount,
    category=category,
    date=date,
    description=description
)

        return redirect("expense_list")

    return render(request, "expenses/expense_form.html")


@login_required
def delete_expense(request, expense_id):
    expense = Expense.objects.get(
    id=expense_id,
    user=request.user
)
    expense.delete()

    return redirect("expense_list")


@login_required
def edit_expense(request, expense_id):
    expense = Expense.objects.get(
    id=expense_id,
    user=request.user
)

    if request.method == "POST":
        expense.title = request.POST["title"]
        expense.amount = request.POST["amount"]
        expense.category = request.POST["category"]
        expense.date = request.POST["date"]
        expense.description = request.POST["description"]

        expense.save()

        return redirect("expense_list")

    return render(
        request,
        "expenses/expense_form.html",
        {"expense": expense}
    )



def register(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect("login")

    else:
        form = RegisterForm()

    return render(
        request,
        "expenses/register.html",
        {"form": form}
    )


def user_login(request):
    if request.method == "POST":
        username = request.POST["username"]
        password = request.POST["password"]

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            login(request, user)
            return redirect("expense_list")

        return render(
            request,
            "expenses/login.html",
            {"error": "Invalid username or password."}
        )

    return render(request, "expenses/login.html")





def user_logout(request):
    logout(request)
    return redirect("login")
























