from django.urls import path
from rest_framework.routers import DefaultRouter

from habits.apps import HabitsConfig
from habits.views import (
    HabitListCreateAPIView,
    HabitPublicListAPIView,
    HabitRetrieveUpdateDestroyAPIView,
)

router = DefaultRouter()

app_name = HabitsConfig.name

urlpatterns = [
    path(r"habits/", HabitListCreateAPIView.as_view(), name="habit-list"),
    path(r"habits/public/", HabitPublicListAPIView.as_view(), name="habit-public"),
    path(
        r"habits/<int:pk>/",
        HabitRetrieveUpdateDestroyAPIView.as_view(),
        name="habit-detail",
    ),
] + router.urls
