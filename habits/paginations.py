from django.conf import settings
from rest_framework.pagination import PageNumberPagination


class HabitPagination(PageNumberPagination):
    """Пагинация списков привычек.

    Размер страницы берётся из settings.PAGE_SIZE; клиент может
    переопределить его query-параметром page_size (не больше
    settings.MAX_PAGE_SIZE).
    """

    page_size = settings.PAGE_SIZE
    page_size_query_param = "page_size"  # кол-во сущностей на странице
    max_page_size = settings.MAX_PAGE_SIZE
