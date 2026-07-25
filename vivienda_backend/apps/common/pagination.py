from rest_framework.pagination import CursorPagination, PageNumberPagination


class DefaultPageNumberPagination(PageNumberPagination):
    """Page-number pagination used for small catalogs (projects, rules, ...)."""

    page_size = 20
    page_size_query_param = "page_size"
    max_page_size = 100


class EventCursorPagination(CursorPagination):
    """Cursor pagination used for append-only, high-volume collections
    such as LeadEvent and Interaction timelines."""

    page_size = 50
    ordering = "-occurred_at"
    page_size_query_param = "page_size"
