import uuid

from django.utils import timezone

from apps.events.models import LeadEvent


def emit_lead_event(
    *,
    lead,
    event_type: str,
    correlation_id=None,
    causation_id=None,
    actor_type: str = "system",
    actor_id: str = "",
    payload: dict | None = None,
    metadata: dict | None = None,
    occurred_at=None,
) -> LeadEvent:
    """Append an immutable LeadEvent. This is the single write path used by
    every service in the platform to record what happened to a lead."""
    return LeadEvent.objects.create(
        lead=lead,
        event_type=event_type,
        occurred_at=occurred_at or timezone.now(),
        actor_type=actor_type,
        actor_id=str(actor_id) if actor_id else "",
        correlation_id=correlation_id or uuid.uuid4(),
        causation_id=causation_id,
        payload=payload or {},
        metadata=metadata or {},
    )
