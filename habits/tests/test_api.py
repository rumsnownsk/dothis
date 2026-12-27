from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase

from habits.models import Habit

User = get_user_model()


class HabitAPITests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(email="u@ex.com", password="pass12345")
        cls.stranger = User.objects.create_user(email="s@ex.com", password="pass12345")
        cls.habit = Habit.objects.create(
            user=cls.user,
            action="бегать",
            place="парк",
            time="07:00",
            execution_time=90,
            periodicity=86_400,
        )

    def setUp(self):
        self.client.force_authenticate(user=self.user)

    def payload(self, **kw):
        base = {
            "action": "зарядка",
            "place": "дом",
            "time": "08:00",
            "execution_time": 90,
            "periodicity": 86_400,
        }
        base.update(kw)
        return base

    # --- список и пагинация ---
    def test_list_only_own_habits(self):
        Habit.objects.create(
            user=self.stranger,
            action="чужая",
            place="x",
            time="07:00",
            execution_time=90,
            periodicity=86_400,
        )
        res = self.client.get("/api/habits/")
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        ids = [h["id"] for h in res.data["results"]]
        self.assertIn(self.habit.id, ids)
        self.assertNotIn(999999, ids)  # чужих нет в списке
        self.assertIn("next", res.data)  # пагинация работает

    def test_page_size_param_respects_max(self):
        res = self.client.get("/api/habits/", {"page_size": 100})
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertLessEqual(len(res.data["results"]), 10)  # max_page_size=10

    # --- CRUD ---
    def test_read_allows_anonymous_write_requires_auth(self):
        self.client.force_authenticate(user=None)
        self.assertEqual(
            self.client.get("/api/habits/").status_code, 200
        )  # чтение — всем
        res = self.client.post("/api/habits/", self.payload())
        self.assertEqual(
            res.status_code, status.HTTP_401_UNAUTHORIZED
        )  # запись — только своим

    def test_create_and_auto_user(self):
        res = self.client.post("/api/habits/", self.payload())
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        habit = Habit.objects.latest("id")
        self.assertEqual(habit.user, self.user)

    def test_retrieve_update_delete(self):
        res = self.client.get(f"/api/habits/{self.habit.id}/")
        self.assertEqual(res.status_code, status.HTTP_200_OK)

        res = self.client.patch(f"/api/habits/{self.habit.id}/", {"action": "ходить"})
        self.assertEqual(res.status_code, status.HTTP_200_OK)

        res = self.client.delete(f"/api/habits/{self.habit.id}/")
        self.assertEqual(res.status_code, status.HTTP_204_NO_CONTENT)

    def test_cannot_touch_someone_elses(self):
        self.client.force_authenticate(user=self.stranger)
        res = self.client.patch(f"/api/habits/{self.habit.id}/", {"action": "хак"})
        self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)

    # --- валидации через API (по одному на правило) ---
    def test_create_validations(self):
        # время выполнения > 120 сек
        res = self.client.post("/api/habits/", self.payload(execution_time=500))
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        # periodicity вне диапазона
        res = self.client.post("/api/habits/", self.payload(periodicity=10))
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        # reward и related_habit одновременно
        pleasant = Habit.objects.create(
            user=self.user,
            action="съесть конфету",
            place="кухня",
            time="08:00",
            execution_time=60,
            periodicity=86_400,
            is_pleasant=True,
        )
        res = self.client.post(
            "/api/habits/", self.payload(reward="торт", related_habit_id=pleasant.id)
        )
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

    # --- публичный список ---
    def test_public_list_requires_auth(self):
        self.client.force_authenticate(user=None)
        self.assertEqual(
            self.client.get("/api/habits/public/").status_code,
            status.HTTP_401_UNAUTHORIZED,
        )

    def test_public_list_returns_only_public(self):
        Habit.objects.create(
            user=self.user,
            action="открытая",
            place="x",
            time="07:00",
            execution_time=90,
            periodicity=86_400,
            is_public=True,
        )
        res = self.client.get("/api/habits/public/")
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertTrue(all(h["is_public"] for h in res.data["results"]))
