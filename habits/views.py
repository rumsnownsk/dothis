from rest_framework.generics import (
    ListAPIView,
    ListCreateAPIView,
    RetrieveUpdateDestroyAPIView,
)
from rest_framework.permissions import IsAuthenticated

from habits.models import Habit
from habits.paginations import HabitPagination
from habits.permissions import IsAuthenticatedForWrite, IsOwnerOrReadOnly
from habits.serializers import HabitSerializer


class HabitListCreateAPIView(ListCreateAPIView):
    """GET: список привычек текущего пользователя с пагинацией.

    Для неавторизованного запроса возвращает публичные привычки (is_public=True).
    Для авторизованного — только его собственные привычки.

    Query-параметры:
        page (int): номер страницы, по умолчанию 1.
        page_size (int): количество записей на странице, по умолчанию 5,
            максимум 10.

    Responses:
        200: страница привычек (HabitSerializer) с пагинацией.
        401: пользователь не авторизован и запрос не публичный (не возникает:
            для анонимов отдается список публичных привычек).

    POST: создание новой привычки для текущего пользователя.

    Тело запроса:
        HabitSerializer: поля модели Habit (action, place, time, is_public,
        periodicity и др.); поле user проставляется из request.user.

    Responses:
        201: привычка создана.
        400: ошибки валидации.
        401: запрос без аутентификации запрещен (AllowAny относится только к
            чтению списка).
    """

    queryset = Habit.objects.all()
    serializer_class = HabitSerializer
    permission_classes = (IsAuthenticatedForWrite,)
    pagination_class = HabitPagination

    def get_queryset(self):
        user = self.request.user
        if user.is_authenticated:
            return Habit.objects.filter(user=user)
        return Habit.objects.filter(is_public=True)


class HabitRetrieveUpdateDestroyAPIView(RetrieveUpdateDestroyAPIView):
    """Обработка одной привычки по первичному ключу.

    Поддерживаемые методы:
        GET: получить привычку (HabitSerializer).
        PUT: полностью обновить привычку.
        PATCH: частично обновить привычку.
        DELETE: удалить привычку.

    Права доступа:
        требуется аутентификация; изменять и удалять может только владелец
        (IsOwnerOrReadOnly возвращает 403 для чужих привычек).

    Responses:
        200: привычка возвращена или обновлена (для GET/PUT/PATCH).
        204: привычка удалена (для DELETE).
        401: не авторизован.
        403: привычка чужая — доступ только на чтение.
        404: привычка не найдена.
    """

    serializer_class = HabitSerializer
    permission_classes = (IsAuthenticated, IsOwnerOrReadOnly)
    queryset = Habit.objects.all()


class HabitPublicListAPIView(ListAPIView):
    """GET: список публичных привычек всех пользователей с пагинацией.

    Возвращает записи с is_public=True, отсортированные по умолчанию
    порядком модели. Требуется аутентификация.

    Query-параметры:
        page (int): номер страницы, по умолчанию 1.
        page_size (int): количество записей на странице, по умолчанию 5,
            максимум 10.

    Responses:
        200: страница публичных привычек (HabitSerializer) с пагинацией.
        401: пользователь не авторизован.
    """

    serializer_class = HabitSerializer
    permission_classes = (IsAuthenticated,)
    pagination_class = HabitPagination

    def get_queryset(self):
        return Habit.objects.filter(is_public=True)
