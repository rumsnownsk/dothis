from rest_framework.permissions import BasePermission, SAFE_METHODS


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