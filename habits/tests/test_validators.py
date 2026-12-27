from django.core.exceptions import ValidationError
from django.test import TestCase

from habits.models import Habit
from habits.validators import (
    validate_execution_time,
    validate_periodicity,
    validate_pleasant_has_no_reward,
    validate_related_is_pleasant,
    validate_reward_or_related,
)


class ValidatorTests(TestCase):
    def test_execution_time(self):
        validate_execution_time(120)  # граница — ок
        with self.assertRaises(ValidationError):
            validate_execution_time(121)

    def test_periodicity(self):
        validate_periodicity(60)  # нижняя граница
        validate_periodicity(604_800)  # верхняя — 7 дней
        for bad in (59, 604_801):
            with self.assertRaises(ValidationError):
                validate_periodicity(bad)

    def test_reward_or_related(self):
        validate_reward_or_related({"reward": "шоколадка"})
        validate_reward_or_related({"related_habit": object()})
        with self.assertRaises(ValidationError):
            validate_reward_or_related({"reward": "торт", "related_habit": object()})

    def test_pleasant_has_no_reward(self):
        validate_pleasant_has_no_reward({"is_pleasant": False, "reward": "торт"})
        with self.assertRaises(ValidationError):
            validate_pleasant_has_no_reward({"is_pleasant": True, "reward": "торт"})
        with self.assertRaises(ValidationError):
            validate_pleasant_has_no_reward(
                {"is_pleasant": True, "related_habit": object()}
            )

    def test_related_is_pleasant(self):
        pleasant = Habit(is_pleasant=True)
        validate_related_is_pleasant(pleasant)
        validate_related_is_pleasant(None)  # пустая связь — норм
        with self.assertRaises(ValidationError):
            validate_related_is_pleasant(Habit(is_pleasant=False))
