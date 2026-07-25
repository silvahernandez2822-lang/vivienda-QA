import logging
import uuid

from celery import shared_task
from django.utils import timezone

logger = logging.getLogger("lead_intelligence")


@shared_task(name="apps.leads.tasks.process_inbound_webhook")
def process_inbound_webhook(channel: str, payload: dict, correlation_id: str | None = None):
    """Entry point for channel webhooks (Meta/Google/WhatsApp/forms).

    Normalizes the raw payload into a CaptureLeadCommand and delegates to
    `normalize_and_capture_lead`. Kept as a separate task so the webhook
    HTTP view can return immediately (202 Accepted) after enqueueing.
    """
    from apps.integrations.adapters import get_channel_adapter

    adapter = get_channel_adapter(channel)
    command = adapter.parse_webhook_payload(payload)
    normalize_and_capture_lead.delay(_serialize_command(command), correlation_id)


@shared_task(name="apps.leads.tasks.normalize_and_capture_lead")
def normalize_and_capture_lead(command_dict: dict, correlation_id: str | None = None):
    from apps.leads.services import CaptureLeadService

    command = _deserialize_command(command_dict)
    if correlation_id:
        command.correlation_id = uuid.UUID(correlation_id)
    lead, dedup = CaptureLeadService().execute(command)
    logger.info("lead.captured", extra={"lead_id": str(lead.id), "correlation_id": correlation_id})
    return {"lead_id": str(lead.id), "deduplication": dedup}


@shared_task(name="apps.leads.tasks.request_next_profile_question")
def request_next_profile_question(lead_id: str):
    from apps.profiling.services import compute_next_question

    return compute_next_question(lead_id)


@shared_task(name="apps.leads.tasks.reprofile_due_leads")
def reprofile_due_leads():
    """Celery Beat task: leads sitting in nurturing/dormant whose
    `next_action_at` is due get pushed back into profiling."""
    from apps.leads.enums import LeadStatus
    from apps.leads.models import Lead
    from apps.leads.services import TransitionLeadStatusService

    due = Lead.objects.filter(
        status__in=[LeadStatus.NURTURING, LeadStatus.DORMANT],
        next_action_at__lte=timezone.now(),
        merged_into__isnull=True,
    )
    count = 0
    for lead in due:
        TransitionLeadStatusService().execute(lead=lead, target_status=LeadStatus.PROFILING, reason="reprofile_due")
        count += 1
    return {"reprofiled": count}


@shared_task(name="apps.leads.tasks.sync_lead_to_crm")
def sync_lead_to_crm(lead_id: str):
    from apps.integrations.services import sync_lead_to_external_crm

    return sync_lead_to_external_crm(lead_id)


def _serialize_command(command) -> dict:
    from dataclasses import asdict

    return asdict(command)


def _deserialize_command(data: dict):
    from apps.leads.services import CaptureLeadCommand, ConsentInput, IdentityInput, SourceInput

    return CaptureLeadCommand(
        identities=[IdentityInput(**i) for i in data.get("identities", [])],
        source=SourceInput(**data.get("source", {})),
        profile_seed=data.get("profile_seed", {}),
        consents=[ConsentInput(**c) for c in data.get("consents", [])],
        idempotency_key=data.get("idempotency_key", ""),
    )
