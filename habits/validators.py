from django.conf import settings
from django.core.exceptions import ValidationError

DAY = 60 * 60 * 24  # 86400
WEEK = DAY * 7  # 604800


def validate_execution_time(value):
    """Время выполнения не больше 120 секунд (2 минуты)."""
    if value > settings.MAX_EXECUTION_TIME:
        raise ValidationError("Время на выполнение не может быть больше 120 секунд.")


def validate_periodicity(value):
    """Привычку нельзя выполнять реже, чем 1 раз в 7 дней."""
    if not 60 <= value <= WEEK:
        raise ValidationError(
            "Интервал должен быть от 60 секунд до 7 дней (604800 секунд)."
        )


def validate_reward_or_related(attrs):
    """
    Полезная привычка вознаграждается чем-то одним:
    либо приятной привычкой (related_habit), либо текстовым вознаграждением (reward).
    """
    if attrs.get("reward") and attrs.get("related_habit"):
        raise ValidationError(
            "Нельзя одновременно указывать вознаграждение и связанную привычку."
        )


def validate_related_is_pleasant(value):
    """В связанные привычки попадают только приятные."""
    if value is not None and not value.is_pleasant:
        raise ValidationError("Связанная привычка должна быть приятной.")


def validate_pleasant_has_no_reward(attrs):
    """У приятной привычки не может быть ни вознаграждения, ни связанной привычки."""
    if attrs.get("is_pleasant"):
        if attrs.get("reward"):
            raise ValidationError("У приятной привычки не может быть вознаграждения.")
        if attrs.get("related_habit"):
            raise ValidationError(
                "У приятной привычки не может быть связанной привычки."
            )
