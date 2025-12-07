# api/views.py
from django.contrib.auth.models import User
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.authtoken.views import ObtainAuthToken
from rest_framework.authtoken.models import Token
from rest_framework.views import APIView
from django.shortcuts import get_object_or_404
from django.db.models import Sum, Q
from datetime import date, timedelta
import calendar

from .serializers import (
    RegisterSerializer, # <-- ИСПРАВЛЕНО
    UserSerializer,
    CoupleSerializer,
    IncomeSerializer,
    ExpenseSerializer,
    ObligatoryPaymentSerializer
)
from .models import Couple, Income, Expense, ObligatoryPayment

# --- Вспомогательные функции ---

# Функция для поиска или создания пары для пользователя
def get_or_create_user_couple(user):
    try:
        # Ищем пару, где пользователь является user1 ИЛИ user2
        couple = Couple.objects.get(Q(user1=user) | Q(user2=user))
        return couple
    except Couple.DoesNotExist:
        # Если пары нет, создаем новую, где текущий пользователь - user1
        return Couple.objects.create(user1=user)
    except Couple.MultipleObjectsReturned:
        # Этого не должно произойти с новой логикой, но на всякий случай
        # Если есть несколько пар, попытаемся вернуть одну из них.
        # В реальном приложении нужно будет разобраться, почему так произошло.
        couples = Couple.objects.filter(Q(user1=user) | Q(user2=user))
        return couples.first()

# --- Представления для Аутентификации и Пользователей ---

# Представление для регистрации нового пользователя
class UserRegistrationView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = RegisterSerializer # <-- ИСПРАВЛЕНО
    permission_classes = [permissions.AllowAny]

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        # При регистрации нового пользователя, сразу создаем для него пару
        # get_or_create_user_couple позаботится о том, чтобы не создать дубликат
        get_or_create_user_couple(user)
        return Response({
            "user": UserSerializer(user, context=self.get_serializer_context()).data,
            "message": "Пользователь успешно зарегистрирован и создана пара.",
        }, status=status.HTTP_201_CREATED)

# Представление для входа пользователя
class CustomAuthToken(ObtainAuthToken):
    def post(self, request, *args, **kwargs):
        serializer = self.serializer_class(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data['user']
        token, created = Token.objects.get_or_create(user=user)
        return Response({
            'token': token.key,
            'user_id': user.pk,
            'username': user.username
        })

# Представление для получения информации о текущем пользователе
class CurrentUserView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        serializer = UserSerializer(request.user)
        return Response(serializer.data)

# --- Представления для Управления Парами ---

class CoupleView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        # Используем нашу новую функцию для получения/создания пары
        couple = get_or_create_user_couple(request.user)
        serializer = CoupleSerializer(couple)
        return Response(serializer.data)

    def post(self, request):
        user = request.user
        try:
            couple = Couple.objects.get(Q(user1=user) | Q(user2=user))
        except Couple.DoesNotExist:
            return Response({"detail": "Пара для пользователя не найдена. Пожалуйста, попробуйте позже."}, status=status.HTTP_404_NOT_FOUND)
        except Couple.MultipleObjectsReturned:
            # Если по какой-то причине есть несколько пар, берем первую
            couples = Couple.objects.filter(Q(user1=user) | Q(user2=user))
            couple = couples.first()

        if couple.user2:
            return Response({"detail": "В вашей паре уже есть второй пользователь."}, status=status.HTTP_400_BAD_REQUEST)

        second_user_identifier = request.data.get('second_user_identifier')
        if not second_user_identifier:
            return Response({"detail": "Требуется email или username второго пользователя."}, status=status.HTTP_400_BAD_REQUEST)

        try:
            # Ищем второго пользователя
            second_user = User.objects.get(Q(username=second_user_identifier) | Q(email=second_user_identifier))
        except User.DoesNotExist:
            return Response({"detail": "Второй пользователь с таким идентификатором не найден."}, status=status.HTTP_404_NOT_FOUND)

        if second_user == user:
            return Response({"detail": "Вы не можете добавить себя в качестве второго пользователя."}, status=status.HTTP_400_BAD_REQUEST)

        # Проверяем, не состоит ли второй пользователь уже в какой-либо паре
        try:
            existing_couple = Couple.objects.get(Q(user1=second_user) | Q(user2=second_user))
            if existing_couple:
                 return Response({"detail": "Второй пользователь уже состоит в паре."}, status=status.HTTP_400_BAD_REQUEST)
        except Couple.DoesNotExist:
            pass # Второй пользователь свободен, продолжаем

        # Привязываем второго пользователя к текущей паре
        couple.user2 = second_user
        couple.save()
        serializer = CoupleSerializer(couple)
        return Response(serializer.data, status=status.HTTP_200_OK)


# Вспомогательная функция для получения объекта Couple текущего пользователя
def get_user_couple_or_raise_permission_error(user):
    try:
        couple = Couple.objects.get(Q(user1=user) | Q(user2=user))
        return couple
    except Couple.DoesNotExist:
        # Если пары не существует, вызываем исключение, которое будет обработано как PermissionDenied
        # Это предотвращает создание новых транзакций без пары
        raise permissions.PermissionDenied("Для работы с бюджетом необходимо создать или присоединиться к паре.")
    except Couple.MultipleObjectsReturned:
        # Если есть дубликаты, берем первый и сообщаем об ошибке (для отладки)
        couples = Couple.objects.filter(Q(user1=user) | Q(user2=user))
        # В продакшене такую пару нужно чистить
        return couples.first()


# 3. Представления для Управления Доходами
class IncomeListCreateView(generics.ListCreateAPIView):
    serializer_class = IncomeSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        couple = get_user_couple_or_raise_permission_error(self.request.user)
        return Income.objects.filter(couple=couple).order_by('-date', '-created_at')

    def perform_create(self, serializer):
        couple = get_user_couple_or_raise_permission_error(self.request.user)
        serializer.save(couple=couple, added_by=self.request.user)

class IncomeDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = IncomeSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        couple = get_user_couple_or_raise_permission_error(self.request.user)
        return Income.objects.filter(couple=couple)


# 4. Представления для Управления Расходами
class ExpenseListCreateView(generics.ListCreateAPIView):
    serializer_class = ExpenseSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        couple = get_user_couple_or_raise_permission_error(self.request.user)
        return Expense.objects.filter(couple=couple).order_by('-date', '-created_at')

    def perform_create(self, serializer):
        couple = get_user_couple_or_raise_permission_error(self.request.user)
        serializer.save(couple=couple, added_by=self.request.user)

class ExpenseDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = ExpenseSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        couple = get_user_couple_or_raise_permission_error(self.request.user)
        return Expense.objects.filter(couple=couple)


# 5. Представления для Управления Обязательными Платежами
class ObligatoryPaymentListCreateView(generics.ListCreateAPIView):
    serializer_class = ObligatoryPaymentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        couple = get_user_couple_or_raise_permission_error(self.request.user)
        return ObligatoryPayment.objects.filter(couple=couple)

    def perform_create(self, serializer):
        couple = get_user_couple_or_raise_permission_error(self.request.user)
        serializer.save(couple=couple)

class ObligatoryPaymentDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = ObligatoryPaymentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        couple = get_user_couple_or_raise_permission_error(self.request.user)
        return ObligatoryPayment.objects.filter(couple=couple)


# 6. Представление для Сводки Бюджета
class BudgetSummaryView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        # Используем новую функцию для получения пары
        couple = get_user_couple_or_raise_permission_error(request.user)

        today = date.today()
        current_month_start = today.replace(day=1)
        # Корректный расчет следующего месяца
        year = current_month_start.year
        month = current_month_start.month
        next_month = month + 1
        next_year = year
        if next_month > 12:
            next_month = 1
            next_year += 1
        next_month_start = date(next_year, next_month, 1)


        # Доходы за текущий месяц
        monthly_income = Income.objects.filter(
            couple=couple,
            date__gte=current_month_start,
            date__lt=next_month_start
        ).aggregate(Sum('amount'))['amount__sum'] or 0

        # Расходы за текущий месяц
        monthly_expense = Expense.objects.filter(
            couple=couple,
            date__gte=current_month_start,
            date__lt=next_month_start
        ).aggregate(Sum('amount'))['amount__sum'] or 0

        # Обязательные платежи за текущий месяц (суммируем все)
        obligatory_payments = ObligatoryPayment.objects.filter(couple=couple)
        total_obligatory_payments_this_month = sum(op.amount for op in obligatory_payments)

        # Текущий баланс (для простоты - за текущий месяц)
        current_balance_this_month = monthly_income - monthly_expense - total_obligatory_payments_this_month

        # Последние 5 транзакций
        recent_transactions = []
        recent_incomes = Income.objects.filter(couple=couple).order_by('-date', '-created_at')[:5]
        recent_expenses = Expense.objects.filter(couple=couple).order_by('-date', '-created_at')[:5]

        for income in recent_incomes:
            recent_transactions.append({
                'id': income.id,
                'type': 'income',
                'amount': income.amount,
                'description': income.description,
                'date': income.date,
                'added_by': income.added_by.username if income.added_by else 'N/A'
            })
        for expense in recent_expenses:
            recent_transactions.append({
                'id': expense.id,
                'type': 'expense',
                'amount': expense.amount,
                'description': expense.description,
                'date': expense.date,
                'added_by': expense.added_by.username if expense.added_by else 'N/A'
            })
        # Сортируем последние транзакции по дате (новейшие сверху)
        recent_transactions.sort(key=lambda x: x['date'], reverse=True)
        recent_transactions = recent_transactions[:5] # Берем только 5 самых последних

        # Также возвращаем список обязательных платежей для отображения
        obligatory_payments_data = ObligatoryPaymentSerializer(obligatory_payments, many=True).data

        return Response({
            'current_balance_this_month': current_balance_this_month,
            'monthly_income': monthly_income,
            'monthly_expense': monthly_expense,
            'total_obligatory_payments_this_month': total_obligatory_payments_this_month,
            'obligatory_payments_list': obligatory_payments_data,
            'recent_transactions': recent_transactions,
            'user_id': request.user.id,
            'username': request.user.username,
        })