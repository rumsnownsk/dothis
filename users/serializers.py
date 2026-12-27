from django.contrib.auth import get_user_model
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from django.utils import timezone
from rest_framework.validators import UniqueValidator

User = get_user_model()

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)
    email = serializers.EmailField(
        validators=[UniqueValidator(
            queryset=User.objects.all(),
            message="Пользователь с таким email уже существует.",
        )]
    )

    class Meta:
        model = User
        fields = ("id", "email", "password")

    # def validate_password(self, value):
    #     validate_password(value)  # длина, простота, сходство с email
    #     return value

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)


class UserSerializer(serializers.ModelSerializer):
    """Полные данные пользователя с вычисляемым признаком модератора.    """
    username = serializers.CharField(
        required=False,
        allow_null=True,
    )

    class Meta:
        model = User
        # password включаем в fields, а exclude убираем совсем
        fields = ["id","email", "username","phone","city","avatar","tg_chat_id"]

    def validate_username(self, value):
        # пустое значение нормализуем в NULL, чтобы не ловить «пустые» дубли
        if not value:
            return None
        # проверяем уникальность, исключая самого себя
        qs = User.objects.filter(username=value)
        if self.instance is not None:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError("Такой логин уже занят.")
        return value
