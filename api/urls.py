
from django.urls import path
from .views import (
    UserRegistrationView, CustomAuthToken, CurrentUserView, CoupleView,
    IncomeListCreateView, IncomeDetailView,
    ExpenseListCreateView, ExpenseDetailView,
    ObligatoryPaymentListCreateView, ObligatoryPaymentDetailView,
    BudgetSummaryView
)

urlpatterns = [
    # Аутентификация
    path('register/', UserRegistrationView.as_view(), name='register'),
    path('login/', CustomAuthToken.as_view(), name='login'),
    path('current-user/', CurrentUserView.as_view(), name='current_user'),

    # Управление парой
    path('couple/', CoupleView.as_view(), name='couple'), # GET для получения, POST для добавления второго пользователя

    # Доходы
    path('incomes/', IncomeListCreateView.as_view(), name='income-list-create'),
    path('incomes/<int:pk>/', IncomeDetailView.as_view(), name='income-detail'),

    # Расходы
    path('expenses/', ExpenseListCreateView.as_view(), name='expense-list-create'),
    path('expenses/<int:pk>/', ExpenseDetailView.as_view(), name='expense-detail'),

    # Обязательные платежи
    path('obligatory-payments/', ObligatoryPaymentListCreateView.as_view(), name='obligatory-payment-list-create'),
    path('obligatory-payments/<int:pk>/', ObligatoryPaymentDetailView.as_view(), name='obligatory-payment-detail'),

    # Сводка бюджета
    path('budget-summary/', BudgetSummaryView.as_view(), name='budget-summary'),
]