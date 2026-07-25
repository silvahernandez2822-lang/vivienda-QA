from django_filters import rest_framework as filters
from rest_framework import viewsets

from apps.common.pagination import EventCursorPagination
from apps.events.models import LeadEvent
from apps.events.api.serializers import LeadEventSerializer


class LeadEventFilter(filters.FilterSet):
    event_type = filters.CharFilter(field_name="event_type")
    lead_id = filters.CharFilter(field_name="lead_id")
    occurred_from = filters.IsoDateTimeFilter(field_name="occurred_at", lookup_expr="gte")
    occurred_to = filters.IsoDateTimeFilter(field_name="occurred_at", lookup_expr="lte")

    class Meta:
        model = LeadEvent
        fields = ["event_type", "lead_id"]


class LeadEventViewSet(viewsets.ReadOnlyModelViewSet):
    """GET /api/v1/events/ and, nested, GET /api/v1/leads/{lead_id}/events/

    Read-only: events are never edited or deleted from the API. Corrections
    are appended as new compensating events by domain services.
    """

    queryset = LeadEvent.objects.all().order_by("-occurred_at")
    serializer_class = LeadEventSerializer
    filterset_class = LeadEventFilter
    pagination_class = EventCursorPagination

    def get_queryset(self):
        qs = super().get_queryset()
        lead_id = self.kwargs.get("lead_id")
        if lead_id:
            qs = qs.filter(lead_id=lead_id)
        return qs
