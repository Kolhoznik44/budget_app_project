
from django.contrib import admin
from .models import Couple, Income, Expense, ObligatoryPayment

admin.site.register(Couple)
admin.site.register(Income)
admin.site.register(Expense)
admin.site.register(ObligatoryPayment)