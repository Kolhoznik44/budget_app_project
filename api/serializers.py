  # serializers.py
from rest_framework import serializers
from django.contrib.auth import get_user_model
from rest_framework.authtoken.models import Token
from .models import Couple, Income, Expense, ObligatoryPayment
from rest_framework.validators import UniqueValidator 

User = get_user_model()

class RegisterSerializer(serializers.ModelSerializer):
    # Добавляем явные поля username и email с UniqueValidator
    email = serializers.EmailField(
        required=True,
        validators=[UniqueValidator(queryset=User.objects.all(), message="Пользователь с таким email уже существует.")]
    )
    username = serializers.CharField(
        required=True,
        validators=[UniqueValidator(queryset=User.objects.all(), message="Пользователь с таким именем уже существует.")]
    )
    password = serializers.CharField(write_only=True, required=True, style={'input_type': 'password'})
    password2 = serializers.CharField(write_only=True, required=True, style={'input_type': 'password'})

    class Meta:
        model = User
        fields = ('username', 'email', 'password', 'password2')
        extra_kwargs = {'password': {'write_only': True}}

    def validate(self, data):
        if data['password'] != data['password2']:
            raise serializers.ValidationError({"password": "Пароли должны совпадать."})
        return data

    def create(self, validated_data):
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            password=validated_data['password']
        )
        Token.objects.create(user=user)
        return user

class UserSerializer(serializers.ModelSerializer):
    """
    Сериализатор для отображения информации о пользователе.
    Поля username и email ТОЛЬКО для чтения.
    """
    class Meta:
        model = User
        fields = ('id', 'username', 'email')
        read_only_fields = ('username', 'email')
        


# --- Сериализаторы для Couple, Income, Expense, ObligatoryPayment ---
class CoupleSerializer(serializers.ModelSerializer):
    # При чтении, будут отображаться полные объекты пользователей
    user1 = UserSerializer(read_only=True)
    user2 = UserSerializer(read_only=True)

    # При записи, можно передавать ID пользователей
    user1_id = serializers.PrimaryKeyRelatedField(queryset=User.objects.all(), source='user1', write_only=True, required=True)
    # Если пара должна всегда состоять из двух пользователей при создании,
    # то user2_id также должен быть required=True.
    # Если второй пользователь может быть добавлен позже (например, по инвайту),
    # то required=False оставляем.
    user2_id = serializers.PrimaryKeyRelatedField(queryset=User.objects.all(), source='user2', write_only=True, required=True) # <-- Изменил на required=True

    class Meta:
        model = Couple
        fields = ['id', 'user1', 'user2', 'user1_id', 'user2_id', 'created_at']
        extra_kwargs = {
            'user1': {'read_only': True},
            'user2': {'read_only': True},
        }

class IncomeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Income
        fields = '__all__'
        read_only_fields = ('id', 'couple', 'added_by', 'created_at')

class ExpenseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Expense
        fields = '__all__'
        read_only_fields = ('id', 'couple', 'added_by', 'created_at')

class ObligatoryPaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = ObligatoryPayment
        fields = '__all__'
        read_only_fields = ('id', 'couple', 'created_at')

