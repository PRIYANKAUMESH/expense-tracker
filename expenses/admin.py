from django.contrib import admin
from .models import Expense     #We're telling Django: "Show my Expense model in the admin panel."

admin.site.register(Expense)