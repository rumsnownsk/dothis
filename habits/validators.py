from django.conf import settings
from django.core.exceptions import ValidationError


def validate_execution_time(value):
    """Время выполнения не больше 120 секунд (2 минуты)."""
    if value > settings.MAX_EXECUTION_TIME:
        raise ValidationError(
            "Время на выполнение не может быть больше 120 секунд."
        )


def validate_periodicity(value):
    """Привычку нельзя выполнять реже, чем 1 раз в 7 дней."""
    if value < 1 or value > 7:
        raise ValidationError(
            "Периодичность должна быть от 1 до 7 дней: привычку нужно выполнять хотя бы раз в неделю."
        )


def validate_reward_or_related(attrs):
    """
    Полезная привычка вознаграждается чем-то одним:
    либо приятной привычкой (related_habit), либо текстовым вознаграждением (reward).
    """
    if attrs.get("reward") and attrs.get("related_habit"):
        raise ValidationError("Нельзя одновременно указывать вознаграждение и связанную привычку.")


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
            raise ValidationError("У приятной привычки не может быть связанной привычки.")