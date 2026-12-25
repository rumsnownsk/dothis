from rest_framework import generics
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework_simplejwt.views import TokenObtainPairView
from .permissions import IsNotAuthenticated

from .serializers import RegisterSerializer, UserSerializer
from users.models import User


class UserRegisterAPIView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    # queryset = User.objects.all()
    permission_classes=(AllowAny,)

    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)

class LoginView(TokenObtainPairView):
    permission_classes = (IsNotAuthenticated,)

class UserCurrentAPIView(generics.RetrieveAPIView):
    serializer_class = UserSerializer
    permission_classes = (IsAuthenticated,)

    def get_object(self):
        # Мы сами говорим: «объект — это request.user»
        return self.request.user