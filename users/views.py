from rest_framework import generics
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework_simplejwt.views import TokenObtainPairView
from .permissions import IsNotAuthenticated

from .serializers import RegisterSerializer, UserSerializer
from users.models import User


class UserRegisterAPIView(generics.CreateAPIView):
    """POST /api/users/register/: регистрация нового пользователя.

    Тело запроса:
        RegisterSerializer: поля регистрации (email, пароль и др. —
        согласно RegisterSerializer).

    Responses:
        201: пользователь создан; возвращаются данные UserSerializer
            (без пароля).
        400: ошибки валидации (неверный формат email, слабый пароль,
            пользователь уже существует).
    """
    serializer_class = RegisterSerializer
    # queryset = User.objects.all()
    permission_classes=(AllowAny,)

    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)

class LoginView(TokenObtainPairView):
    """POST /api/users/login/: получение JWT-токенов по учётным данным.

    Тело запроса:
        email (str): email пользователя.
        password (str): пароль.

    Ответ:
        200: {"refresh": "<refresh-токен>", "access": "<access-токен>"}.

    Responses:
        200: пара токенов (access + refresh) для аутентификации.
        401: неверные учётные данные (token_blacklist / simple-jwt отвечает
            401 с описанием ошибки).

    Доступ только для неавторизованных (IsNotAuthenticated): уже вошедшему
    пользователю логиниться заново незачем.
    """
    permission_classes = (IsNotAuthenticated,)

class UserCurrentAPIView(generics.RetrieveAPIView):
    """GET /api/users/current/: данные текущего авторизованного пользователя.

    Возвращает UserSerializer для request.user — «кто я» для фронтенда.

    Responses:
        200: данные текущего пользователя (UserSerializer).
        401: запрос без аутентификации.
    """
    serializer_class = UserSerializer
    permission_classes = (IsAuthenticated,)

    def get_object(self):
        # Мы сами говорим: «объект — это request.user»
        return self.request.user