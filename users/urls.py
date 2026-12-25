from rest_framework.permissions import AllowAny
from rest_framework_simplejwt.views import TokenObtainPairView

from users.apps import UsersConfig
from users.views import UserRegisterAPIView, UserCurrentAPIView, LoginView
from django.urls import path

app_name = UsersConfig.name

urlpatterns = [
    path("register/", UserRegisterAPIView.as_view(), name="register"),
    path("login/", LoginView.as_view(permission_classes=(AllowAny,)), name="login",
         ),
    path("current/", UserCurrentAPIView.as_view(), name="current-user"),
]
