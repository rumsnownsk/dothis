import logging
import requests
from celery import shared_task
from django.core.mail import send_mail
from django.utils import timezone
from habits.models import Habit
from datetime import timedelta

from config.settings import TELEGRAM_URL, TELEGRAM_TOKEN

logger = logging.getLogger(__name__)

@shared_task
def send_reminder_email(habit_id: int):
    """Отправить email-напоминание о привычке.

        Загружает привычку по id и отправляет письмо, если у неё включена
        рассылка (is_send_email) и у владельца заполнен email.

        Args:
            habit_id (int): идентификатор привычки из таблицы habits.

        Returns:
            str: человекочитаемый итог — куда ушло письмо либо почему не ушло.
        """
    habit = Habit.objects.get(id=habit_id)
    if habit.is_send_email and habit.user and habit.user.email:
        logger.info(
            "Письмо: «%s» -> %s (интервал %s сек)",
            habit.action,
            habit.user.email,
            habit.periodicity,
        )
        send_mail(
            subject="Напоминание о привычке",
            message=f"Пора: {habit.action} в {habit.place} в {habit.time}!",
            from_email=None,  # возьмётся DEFAULT_FROM_EMAIL
            recipient_list=[habit.user.email],
        )
        return f"Кем отправлено: {habit.user.email}"
    logger.info(
        "Не отправлено: «%s» (Привычка не помечена для рассылки на почту - %s)",
        habit.action,
        habit.user.email if habit.user else "no-email",
    )
    return "Напоминание не помечено для отправки на почту"

@shared_task
def send_reminder_telegram(chat_id, action):
    """Отправить напоминание в Telegram.

    Вызывает Bot API метод sendMessage и логирует текст ответа Telegram
    (там видно и статус, и причину ошибки вроде chat not found).

    Args:
        chat_id (str | int): id чата пользователя, ранее сохранённый
            в поле tg_chat_id после первого сообщения боту.
        action (str): текст напоминания — название действия привычки.

    Returns:
        None: результат пишется в лог, а не возвращается.
    """
    params = {
        'text': action,
        'chat_id': chat_id
    }

    response = requests.get(f"{TELEGRAM_URL}{TELEGRAM_TOKEN}/sendMessage", params=params, timeout=10)
    logger.info("Ответ Telegram: %s", response.text)

@shared_task
def send_due_reminders():
    """Обходной диспетчер: найти привычки, время которых подошло, и разослать напоминания.

    Запускается по расписанию (beat). Для каждой привычки проверяет,
    истёк ли интервал с прошлого напоминания (last_notified_at +
    periodicity), а при периодичности от суток и больше — совпадает ли
    назначенное время с текущим. Подходящим привычкам ставит в очередь
    задачи отправки письма и Telegram-сообщения и обновляет
    last_notified_at.

    Returns:
        str: отметка времени последнего прохода в формате дд-мм-гггг чч:мм.
    """
    now = timezone.localtime()
    for habit in Habit.objects.all():
        user = habit.user

        last = habit.last_notified_at
        interval = timedelta(seconds=habit.periodicity)

        # 1) основной фильтр: не истёк ли интервал с прошлого напоминания
        if last is not None and last + interval > now:
            continue

        # 2) для периодичности от суток и больше — дополнительно ловим назначенное время
        if habit.periodicity >= 86400:
            if (habit.time.hour, habit.time.minute) != (now.hour, now.minute):
                continue

        send_reminder_email.delay(habit.id)

        if user and user.tg_chat_id:
            send_reminder_telegram.delay(user.tg_chat_id, habit.action)
        habit.last_notified_at = now

        try:
            habit.save(update_fields=["last_notified_at"])
        except Exception:
            logger.exception("Не смог сохранить last_notified_at для habit %s", habit.id)

    return f"Проверено {now.strftime('%d-%m-%Y')} {now:%H:%M}"
