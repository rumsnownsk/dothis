from django.conf import settings
from rest_framework.pagination import PageNumberPagination


class HabitPagination(PageNumberPagination):
    page_size = settings.PAGE_SIZE
    page_size_query_param = ("page_size",)  # кол-во сущностей на странице
    max_page_size = settings.MAX_PASE_SIZE
