from rest_framework import serializers

from habits.models import Habit
from .validators import (
    validate_reward_or_related,
    validate_pleasant_has_no_reward,
    validate_related_is_pleasant, validate_periodicity,
)


class HabitSerializer(serializers.ModelSerializer):
    user = serializers.HiddenField(default=serializers.CurrentUserDefault())
    related_habit = serializers.StringRelatedField(read_only=True)
    related_habit_id = serializers.PrimaryKeyRelatedField(
        source="related_habit",
        queryset=Habit.objects.none(),
        required=False,
        allow_null=True,
        validators=[validate_related_is_pleasant],
    )
    periodicity = serializers.IntegerField(validators=[validate_periodicity])

    class Meta:
        model = Habit
        fields = (
            "id", "user", "action", "place", "time", "execution_time",
            "periodicity", "is_pleasant", "related_habit", "related_habit_id",
            "reward", "is_public", "is_send_email",
        )
        # указываем возможные Валидации на уровне всего сериализатора
        validators = [
            validate_reward_or_related,
            validate_pleasant_has_no_reward,
        ]
        read_only_fields = ("id",)


    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        request = self.context.get("request")
        # в списке связанных — только приятные привычки текущего владельца
        if request and request.user.is_authenticated:
            pleasant = Habit.objects.filter(user=request.user, is_pleasant=True)
            self.fields["related_habit_id"].queryset = pleasant