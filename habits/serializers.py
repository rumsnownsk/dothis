from rest_framework import serializers

from habits.models import Habit

from .validators import (
    validate_execution_time,
    validate_periodicity,
    validate_pleasant_has_no_reward,
    validate_related_is_pleasant,
    validate_reward_or_related,
)


class HabitSerializer(serializers.ModelSerializer):
    """Сериализатор привычки: создание, просмотр и редактирование.

    Поля:
        id (int, read-only): идентификатор привычки.
        user (hidden): владелец; проставляется автоматически из
            CurrentUserDefault, в запросе не указывается.
        action (str): действие привычки.
        place (str): место выполнения.
        time (time): время выполнения.
        execution_time (int): длительность выполнения в секундах
            (не более 120 — проверяет validate_periodicity/модель).
        periodicity (int): интервал выполнения в секундах; допустимо
            от 60 секунд до 7 дней (604 800) — проверяет
            validate_periodicity.
        is_pleasant (bool): признак приятной привычки.
        related_habit (read-only): связанная привычка — строковое
            представление (StringRelatedField).
        related_habit_id (int, optional): идентификатор связанной
            приятной привычки; может быть null. Проверяется
            validate_related_is_pleasant: ссылаться можно только на
            приятную привычку.
        reward (str): вознаграждение за выполнение.
        is_public (bool): публичный доступ к привычке.
        is_send_email (bool): отправлять ли напоминание на email.

    Кросс-валидации (уровень сериализатора):
        validate_reward_or_related: указано либо вознаграждение, либо
            связанная привычка — не оба сразу.
        validate_pleasant_has_no_reward: у приятной привычки не может
            быть вознаграждения или связанной привычки.

    Динамика полей:
        в __init__ queryset related_habit_id ограничивается приятными
        привычками текущего пользователя — в списке для выбора нет
        чужих привычек; для анонимного запроса выбор пуст.
    """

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
    execution_time = serializers.IntegerField(
        validators=[validate_execution_time]
    )  # ← добавить

    class Meta:
        model = Habit
        fields = (
            "id",
            "user",
            "action",
            "place",
            "time",
            "execution_time",
            "periodicity",
            "is_pleasant",
            "related_habit",
            "related_habit_id",
            "reward",
            "is_public",
            "is_send_email",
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
