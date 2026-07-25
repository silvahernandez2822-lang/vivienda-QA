"""Adapter contracts (Protocols) for every external system the platform
talks to. Real integrations must implement these Protocols; for the
hackathon/MVP only mock adapters are wired (spec section 15)."""
from typing import Protocol


class ExternalReference(dict):
    """`{"external_id": "...", "url": "..."}`-shaped reference."""


class SendResult(dict):
    """`{"success": bool, "provider_message_id": "...", ...}`."""


class AffiliationResult(dict):
    """`{"is_affiliate": bool, "verified": bool, "segment": "..."}`."""


class CRMPort(Protocol):
    def upsert_lead(self, lead) -> ExternalReference: ...
    def push_event(self, event) -> None: ...


class MessagingPort(Protocol):
    def send_message(self, recipient: str, template: str, context: dict) -> SendResult: ...


class AffiliationVerificationPort(Protocol):
    def verify(self, identity) -> AffiliationResult: ...


class CalendarPort(Protocol):
    def get_availability(self, advisor_id, date_range): ...
    def create_event(self, appointment): ...
