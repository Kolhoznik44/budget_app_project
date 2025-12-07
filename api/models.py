# models.py
from django.db import models
from django.conf import settings # Используем settings для доступа к AUTH_USER_MODEL

# Модель для пары (муж и жена)
# Это свяжет двух пользователей в одну семью
class Couple(models.Model):
    # Пользователь 1 (например, муж). Используем ForeignKey, так как пользователь может
    # быть частью разных пар в разное время (хотя в приложении обычно активна одна).
    # RELATED_NAME: 'couples_as_user1' позволяет получить все пары, где этот User является user1.
    user1 = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='couples_as_user1')
    
    # Пользователь 2 (например, жена). Может быть NULL, если пара еще не сформирована полностью.
    # RELATED_NAME: 'couples_as_user2' позволяет получить все пары, где этот User является user2.
    user2 = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='couples_as_user2', null=True, blank=True)

    # Дата создания пары (для отслеживания)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
    
        unique_together = ('user1', 'user2')

        # Ограничение: user1 не может быть таким же, как user2
        constraints = [
            models.CheckConstraint(
                check=~models.Q(user1=models.F('user2')),
                name='user1_cannot_be_user2_in_couple'
            )
        ]

    def __str__(self):
        # Отображение в админке
        if self.user2:
            return f'{self.user1.username} & {self.user2.username}'
        return f'{self.user1.username} (ожидает второго)'

# Модель для доходов
class Income(models.Model):
    amount = models.DecimalField(max_digits=10, decimal_places=2) 
    description = models.CharField(max_length=255)
    date = models.DateField()
    couple = models.ForeignKey(Couple, on_delete=models.CASCADE, related_name='incomes')
    # Используем settings.AUTH_USER_MODEL
    added_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='added_incomes')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'Доход {self.amount} от {self.date} ({self.couple})'

# Модель для расходов
class Expense(models.Model):
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    description = models.CharField(max_length=255)
    date = models.DateField()
    couple = models.ForeignKey(Couple, on_delete=models.CASCADE, related_name='expenses')

    added_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='added_expenses')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'Расход {self.amount} от {self.date} ({self.couple})'

# Модель для обязательных ежемесячных платежей
class ObligatoryPayment(models.Model):
    name = models.CharField(max_length=255)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    due_day_of_month = models.PositiveSmallIntegerField() # Число от 1 до 31
    couple = models.ForeignKey(Couple, on_delete=models.CASCADE, related_name='obligatory_payments')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.name} - {self.amount} до {self.due_day_of_month} числа ({self.couple})'