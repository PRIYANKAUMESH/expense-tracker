from django.shortcuts import render, redirect
from django.db.models import Sum
from django.utils import timezone
from .models import Expense


def expense_list(request):
    expenses = Expense.objects.all()

    total_expenses = expenses.aggregate(
        total=Sum("amount")
    )["total"] or 0

    expense_count = expenses.count()
    current_month = timezone.now().month
    current_year = timezone.now().year
    monthly_expenses = expenses.filter(
    date__month=current_month,
    date__year=current_year
).aggregate(
    total=Sum("amount")
)["total"] or 0

    
    category_expenses = (
    expenses
    .values("category")
    .annotate(total=Sum("amount"))
    .order_by("-total")
)

    return render(
        request,
        "expenses/expense_list.html",
        {
            "expenses": expenses,
            "total_expenses": total_expenses,
            "expense_count": expense_count,
            "monthly_expenses": monthly_expenses,
            "category_expenses": category_expenses,
        }
    )
def add_expense(request):
    if request.method == "POST":       # checks whether the user has submitted the form
        title = request.POST["title"]
        amount = request.POST["amount"]
        category = request.POST["category"]
        date = request.POST["date"]
        description = request.POST["description"]

        Expense.objects.create(          #creates a new record in our database
            title=title,
            amount=amount,
            category=category,
            date=date,
            description=description
        )

        return redirect("expense_list")

    return render(request, "expenses/expense_form.html")


def delete_expense(request, expense_id):
    expense = Expense.objects.get(id=expense_id)
    expense.delete()

    return redirect("expense_list")


def edit_expense(request, expense_id):
    expense = Expense.objects.get(id=expense_id)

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





































