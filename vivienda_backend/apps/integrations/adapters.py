"""Mock adapters implementing the ports in `apps.integrations.ports`.

They simulate external systems deterministically so the whole MVP flow can
be demonstrated end-to-end without live credentials (spec sections 2 and
15). Swap these for real adapters behind the same interface later.
"""
import logging
import uuid
from dataclasses import dataclass, field

logger = logging.getLogger("lead_intelligence")


class MockCRMAdapter:
    def upsert_lead(self, lead):
        external_id = f"mock-crm-{lead.id}"
        logger.info("crm.upsert_lead", extra={"lead_id": str(lead.id)})
        return {"external_id": external_id, "url": f"https://mock-crm.local/leads/{external_id}"}

    def push_event(self, event):
        logger.info("crm.push_event", extra={"lead_id": str(event.lead_id)})
        return None


class MockMessagingAdapter:
    def send_message(self, recipient: str, template: str, context: dict):
        logger.info("messaging.send", extra={"lead_id": context.get("lead_id")})
        return {"success": True, "provider_message_id": str(uuid.uuid4()), "recipient": recipient, "template": template}


class MockAffiliationAdapter:
    def verify(self, identity):
        # Deterministic mock: affiliation depends on a hash of the identity
        # value so demo results are stable across runs.
        value = identity.get("normalized_value", "") if isinstance(identity, dict) else str(identity)
        is_affiliate = bool(sum(ord(c) for c in value) % 2 == 0) if value else False
        return {"is_affiliate": is_affiliate, "verified": True, "segment": "colsubsidio" if is_affiliate else ""}


class MockCalendarAdapter:
    def get_availability(self, advisor_id, date_range):
        return {"advisor_id": str(advisor_id), "date_range": date_range, "slots": []}

    def create_event(self, appointment):
        return {"external_calendar_id": f"mock-cal-{appointment.id}"}


@dataclass
class ChannelParsedCommand:
    identities: list = field(default_factory=list)
    source: dict = field(default_factory=dict)
    profile_seed: dict = field(default_factory=dict)
    consents: list = field(default_factory=list)


class BaseChannelAdapter:
    channel_code = "generic"

    def parse_webhook_payload(self, payload: dict):
        from apps.leads.services import CaptureLeadCommand, ConsentInput, IdentityInput, SourceInput
        from django.utils import timezone

        identities = []
        if payload.get("phone"):
            identities.append(IdentityInput(identity_type="phone", raw_value=payload["phone"]))
        if payload.get("email"):
            identities.append(IdentityInput(identity_type="email", raw_value=payload["email"]))

        return CaptureLeadCommand(
            identities=identities,
            source=SourceInput(
                channel=self.channel_code,
                campaign=payload.get("campaign_name", payload.get("campaign", "")),
                campaign_id=payload.get("campaign_id", ""),
                ad_id=payload.get("ad_id", ""),
                external_lead_id=payload.get("lead_id", payload.get("id", "")),
                captured_at=timezone.now(),
                raw_payload=payload,
            ),
            profile_seed={"preferred_name": payload.get("full_name", payload.get("name", ""))},
            consents=[ConsentInput(consent_type="marketing_contact", granted=True, channel=self.channel_code)],
        )


class MetaLeadsAdapter(BaseChannelAdapter):
    channel_code = "meta_ads"


class GoogleLeadsAdapter(BaseChannelAdapter):
    channel_code = "google_ads"


class WhatsAppAdapter(BaseChannelAdapter):
    channel_code = "whatsapp"

    def parse_webhook_payload(self, payload: dict):
        from apps.leads.services import CaptureLeadCommand, ConsentInput, IdentityInput, SourceInput
        from django.utils import timezone

        return CaptureLeadCommand(
            identities=[IdentityInput(identity_type="whatsapp", raw_value=payload.get("from", ""))],
            source=SourceInput(channel=self.channel_code, captured_at=timezone.now(), raw_payload=payload),
            profile_seed={"preferred_name": payload.get("profile_name", "")},
            consents=[ConsentInput(consent_type="whatsapp_templates", granted=True, channel=self.channel_code)],
        )


class GenericFormAdapter(BaseChannelAdapter):
    channel_code = "landing"


_CHANNEL_ADAPTERS = {
    "meta_ads": MetaLeadsAdapter(),
    "meta": MetaLeadsAdapter(),
    "google_ads": GoogleLeadsAdapter(),
    "google": GoogleLeadsAdapter(),
    "whatsapp": WhatsAppAdapter(),
}

_crm_adapter = MockCRMAdapter()
_messaging_adapter = MockMessagingAdapter()
_affiliation_adapter = MockAffiliationAdapter()
_calendar_adapter = MockCalendarAdapter()


def get_channel_adapter(channel: str) -> BaseChannelAdapter:
    return _CHANNEL_ADAPTERS.get(channel, GenericFormAdapter())


def get_crm_adapter() -> MockCRMAdapter:
    return _crm_adapter


def get_messaging_adapter() -> MockMessagingAdapter:
    return _messaging_adapter


def get_affiliation_adapter() -> MockAffiliationAdapter:
    return _affiliation_adapter


def get_calendar_adapter() -> MockCalendarAdapter:
    return _calendar_adapter
