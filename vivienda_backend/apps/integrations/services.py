from django.utils import timezone

from apps.events.enums import EventType
from apps.events.services import emit_lead_event
from apps.integrations.adapters import get_affiliation_adapter, get_crm_adapter
from apps.integrations.models import ExternalSync


def sync_lead_to_external_crm(lead_id: str):
    from apps.leads.models import Lead

    lead = Lead.objects.get(id=lead_id)
    sync, _ = ExternalSync.objects.get_or_create(lead=lead, system="crm")
    sync.last_attempted_at = timezone.now()

    try:
        reference = get_crm_adapter().upsert_lead(lead)
        sync.status = "synced"
        sync.external_id = reference["external_id"]
        sync.last_synced_at = timezone.now()
        sync.payload = reference
        sync.last_error = ""
        emit_lead_event(lead=lead, event_type=EventType.LEAD_SYNCED_TO_CRM, payload=reference)
    except Exception as exc:  # pragma: no cover - mock adapter should not raise
        sync.status = "failed"
        sync.last_error = str(exc)
    sync.save()
    return {"lead_id": lead_id, "status": sync.status, "external_id": sync.external_id}


def verify_affiliation(lead) -> dict:
    """Simulated affiliation verification (spec: real integration is out of
    MVP scope, must be represented via an adapter interface)."""
    identity = {
        "normalized_value": lead.document_hash or lead.primary_phone or lead.primary_email or str(lead.id)
    }
    result = get_affiliation_adapter().verify(identity)

    profile = getattr(lead, "profile", None)
    if profile:
        profile.affiliation_status = "affiliate" if result["is_affiliate"] else "non_affiliate"
        profile.affiliation_verified = result["verified"]
        profile.affiliation_verified_at = timezone.now()
        profile.colsubsidio_segment = result.get("segment", "")
        profile.save()

    emit_lead_event(
        lead=lead,
        event_type=EventType.LEAD_AFFILIATION_VERIFIED,
        payload={"is_affiliate": result["is_affiliate"], "segment": result.get("segment", "")},
    )
    return result
