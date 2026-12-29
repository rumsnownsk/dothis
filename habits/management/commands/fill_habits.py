import random
from datetime import time as dtime

from django.core.management.base import BaseCommand

from habits.models import Habit
from users.models import User

ACTIONS = [
    ("пробегать 2 км вокруг квартала", "Парк «Сосновый бор»", False),
    ("делать зарядку 15 минут", "Квартира", False),
    ("читать 10 страниц книги", "Диван в гостиной", False),
    ("медитировать 10 минут", "Балкон", False),
    ("писать 200 слов в дневник", "Рабочий стол", False),
    ("выпить стакан воды", "Кухня", False),
    ("проверять входящие до обеда", "Офис", False),
    ("выходить на прогулку после ужина", "Двор дома", False),
]

PLEASANT = [
    ("принять ванну с пеной", "Ванная"),
    ("съесть кусок тёмного шоколада", "Кухня"),
    ("посмотреть серию любимого сериала", "Диван"),
    ("заказать десерт", "Ресторан"),
    ("послушать подкаст с чашкой кофе", "Кресло"),
]


class Command(BaseCommand):
    help = "Заполняет базу фейковыми привычками"

    def add_arguments(self, parser):
        parser.add_argument("--count", type=int, default=10)

    def handle(self, *args, **options):
        users = list(User.objects.all())
        if not users:
            self.stdout.write(
                self.style.ERROR("Нет пользователей — сначала создайте их")
            )
            return

        for _ in range(options["count"]):
            user = random.choice(users)
            action, place, _ = random.choice(ACTIONS)
            habit = Habit.objects.create(
                user=user,
                action=action,
                place=place,
                time=dtime(random.randint(6, 22), random.choice([0, 15, 30, 45])),
                periodicity=random.choice([1, 1, 1, 2, 3, 7]),
                execution_time=random.randint(20, 120),
                is_public=random.random() < 0.4,
            )
            # с шансом 50% полезной привычке выдаём вознаграждение:
            # либо приятную привычку, либо текстовое
            if random.random() < 0.5:
                if random.random() < 0.5:
                    pleasant = random.choice(PLEASANT)
                    pleasant_habit, _ = Habit.objects.get_or_create(
                        user=user,
                        action=pleasant[0],
                        defaults={
                            "place": pleasant[1],
                            "time": habit.time,
                            "is_pleasant": True,
                            "execution_time": 60,
                        },
                    )
                    habit.related_habit = pleasant_habit
                else:
                    habit.reward = random.choice(
                        ["съесть пирожное", "полчаса игры", "покупка мелочи"]
                    )
                habit.save(update_fields=["related_habit", "reward"])

        self.stdout.write(self.style.SUCCESS(f"Создано {options['count']} привычек"))
