from django.urls import path
from rest_framework.permissions import AllowAny

from users.apps import UsersConfig
from users.views import LoginView, UserCurrentAPIView, UserRegisterAPIView

app_name = UsersConfig.name

urlpatterns = [
    path("register/", UserRegisterAPIView.as_view(), name="register"),
    path(
        "login/",
        LoginView.as_view(permission_classes=(AllowAny,)),
        name="login",
    ),
    path("current/", UserCurrentAPIView.as_view(), name="current-user"),
]
