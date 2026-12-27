from rest_framework.permissions import SAFE_METHODS, BasePermission


class IsOwnerOrReadOnly(BasePermission):
    """Чтение доступно любому, изменение и удаление — только владельцу.

    Безопасные методы (GET, HEAD, OPTIONS) разрешены всем запросам;
    для остальных методов проверяется, что obj.user совпадает
    с request.user, иначе доступ запрещается (403).
    """

    def has_object_permission(self, request, view, obj):
        if request.method in SAFE_METHODS:
            return True
        return obj.user == request.user


class IsAuthenticatedForWrite(BasePermission):
    """Чтение доступно любому, запись — только авторизованным.

    GET, HEAD, OPTIONS (SAFE_METHODS) — разрешены всем, включая анонимов.
    POST, PUT, PATCH, DELETE — только аутентифицированным пользователям.
    """

    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True
        return bool(request.user and request.user.is_authenticated)
