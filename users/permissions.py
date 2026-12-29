from rest_framework.permissions import BasePermission


class IsNotAuthenticated(BasePermission):
    """Доступ только неаутентифицированным — регистрация и логин."""

    message = "Вы уже авторизованы."

    def has_permission(self, request, view):
        return not request.user.is_authenticated
