from django.contrib import admin
from django.utils.html import format_html

from habits.models import Habit
from users.models import User


@admin.register(Habit)
class HabitAdmin(admin.ModelAdmin):
    list_display = (
        "action",
        "user",
        "time",
        "place",
        "pleasant_mod",
        "is_public_mod",
        "periodicity_mod",
    )
    list_filter = ("is_pleasant", "is_public", "periodicity")
    search_fields = ("action", "place", "user__email")
    raw_id_fields = ("related_habit",)

    fieldsets = (
        (
            "Основное",
            {
                "fields": (
                    "user",
                    "action",
                    "place",
                    "time",
                    "execution_time",
                    "periodicity",
                )
            },
        ),
        ("Тип и связи", {"fields": ("is_pleasant", "related_habit", "reward")}),
        ("Публикация", {"fields": ("is_public",)}),
    )

    @admin.display(description="Приятная?", ordering="is_pleasant")
    def pleasant_mod(self, obj):
        color, mark = ("#28a745", "✓") if obj.is_pleasant else ("#dc3545", "✗")
        return format_html(
            '<div style="text-align: center; font-size: 24px; color: {} !important">{}</div>',
            color,
            mark,
        )

    @admin.display(description="Публичная", ordering="is_pleasant")
    def is_public_mod(self, obj):
        color, mark = ("#28a745", "✓") if obj.is_public else ("#dc3545", "✗")
        return format_html(
            '<div style="text-align: center; font-size: 24px; color: {} !important">{}</div>',
            color,
            mark,
        )

    @admin.display(description="Период (дни)")
    def periodicity_mod(self, obj):
        return format_html('<div style="text-align: center">{}</div>', obj.periodicity)


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_filter = ("is_staff", "is_superuser", "city")
    list_display = ("id", "email", "phone", "city", "user_role")
    ordering = ("-id",)
    search_fields = ("email", "phone")

    def user_role(self, obj):
        if obj.is_superuser:
            return format_html(
                '<span style="{}">СуперЮзер</span>', "color: red; font-weight: bold;"
            )
        elif obj.is_staff:
            return format_html(
                '<span style="{}">Администратор</span>',
                "color: orange; font-weight: bold;",
            )
        else:
            return "Пользователь"

    user_role.short_description = "Роль"
    user_role.admin_order_field = (
        "is_staff"  # Позволяет кликать и сортировать по этому столбцу
    )
