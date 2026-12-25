from habits.apps import HabitsConfig
from rest_framework.routers import DefaultRouter
from django.urls import path

from habits.views import (
    HabitListCreateAPIView,
    HabitRetrieveUpdateDestroyAPIView, HabitPublicListAPIView
)

router = DefaultRouter()

app_name = HabitsConfig.name

urlpatterns = [
    path(r"habits/", HabitListCreateAPIView.as_view(), name="habit-list"),
    path(r"habits/public/", HabitPublicListAPIView.as_view(), name="habit-public"),
    path(r"habits/<int:pk>/", HabitRetrieveUpdateDestroyAPIView.as_view(), name="habit-detail"),
] + router.urls

