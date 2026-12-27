from django.conf import settings
from django.db import models
from .validators import (
    validate_execution_time,
    validate_periodicity,
    validate_reward_or_related,
    validate_related_is_pleasant,
    validate_pleasant_has_no_reward,
)


class Habit(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name="habits",
        help_text="Указать владельца",
        verbose_name="Владелец"
    )
    place = models.CharField(
        max_length=255, verbose_name="Место", help_text="Место выполнения привычки"
    )
    time = models.TimeField(
        verbose_name="Время", help_text="Время, когда выполнять привычку"
    )
    action = models.CharField(
        max_length=255, verbose_name="Действие", help_text="Что делать"
    )
    is_pleasant = models.BooleanField(
        default=False, verbose_name="Признак приятной привычки", help_text="True — приятная (вознаграждение), False — полезная",
    )
    related_habit = models.ForeignKey(
        "self",
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name="related_to",
        verbose_name="связанная привычка",
        help_text="Приятная привычка, следующая за полезной"
    )
    periodicity = models.PositiveIntegerField(
        default=3600,
        validators=[validate_periodicity],
        verbose_name="Периодичность (в секундах)",
        help_text="Периодичность выполнения в секундах (по умолчанию - 1 час)",
    )
    reward = models.CharField(
        max_length=255, blank=True, null=True, verbose_name="Вознаграждение"
    )
    execution_time = models.PositiveSmallIntegerField(
        validators=[validate_execution_time],
        verbose_name="Время на выполнение (сек)",
        help_text="He больше 2 минут"
    )
    last_notified_at = models.DateTimeField(null=True, blank=True)
    is_public = models.BooleanField(
        default=False, verbose_name="Публичная?", help_text="Показывать другим пользователям"
    )
    is_send_email = models.BooleanField(
        default=False, verbose_name="Отправлять на почту?", help_text="Отправлять ли на почту"
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Дата создания",
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name="Дата изменения",
    )

    class Meta:
        verbose_name = "Привычка"
        verbose_name_plural = "Привычки"
        ordering = ["id"]

    def __str__(self):
        return f"Я буду {self.action} в {self.time} в {self.place}"

    def clean(self):
        validate_reward_or_related(
            {"related_habit": self.related_habit, "reward": self.reward}
        )
        validate_related_is_pleasant(self.related_habit)
        validate_pleasant_has_no_reward(
            {
                "is_pleasant": self.is_pleasant,
                "related_habit": self.related_habit,
                "reward": self.reward
            }
        )

    def save(self, *args, **kwargs):
        self.full_clean()  # чистка и при программном сохранении
        super().save(*args, **kwargs)

    @property
    def next_run_anchor(self):
        """Время первых напоминаний в сутки: 08:00, 12:48, 17:36 и далее каждые periodicity."""


