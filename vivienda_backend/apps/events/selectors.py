from apps.events.models import LeadEvent


def events_for_lead(lead_id, event_type: str | None = None):
    qs = LeadEvent.objects.filter(lead_id=lead_id)
    if event_type:
        qs = qs.filter(event_type=event_type)
    return qs.order_by("-occurred_at")


def all_events(event_type: str | None = None):
    qs = LeadEvent.objects.all()
    if event_type:
        qs = qs.filter(event_type=event_type)
    return qs.order_by("-occurred_at")
