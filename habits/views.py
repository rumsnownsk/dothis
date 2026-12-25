from rest_framework.generics import ListCreateAPIView, RetrieveUpdateDestroyAPIView, ListAPIView
from rest_framework.permissions import AllowAny, IsAuthenticated
from habits.models import Habit
from habits.paginations import HabitPagination
from habits.permissions import IsOwnerOrReadOnly
from habits.serializers import HabitSerializer


class HabitListCreateAPIView(ListCreateAPIView):
    serializer_class = HabitSerializer
    permission_classes = (AllowAny,)
    pagination_class = HabitPagination

    def get_queryset(self):
        user = self.request.user
        if user.is_authenticated:
            return Habit.objects.filter(user=user)
        return Habit.objects.filter(is_public=True)


class HabitRetrieveUpdateDestroyAPIView(RetrieveUpdateDestroyAPIView):
    serializer_class = HabitSerializer
    permission_classes = (IsAuthenticated, IsOwnerOrReadOnly)
    queryset = Habit.objects.all()


class HabitPublicListAPIView(ListAPIView):
    serializer_class = HabitSerializer
    permission_classes = (IsAuthenticated,)
    pagination_class = HabitPagination

    def get_queryset(self):
        return Habit.objects.filter(is_public=True)
