import uuid
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional

from django.db import transaction
from django.utils import timezone

from apps.common.normalization import hash_document, normalize_email, normalize_phone
from apps.events.enums import EventType
from apps.events.services import emit_lead_event
from apps.leads.enums import LeadStatus
from apps.leads.models import Consent, Lead, LeadIdentity, LeadSource
from apps.leads.selectors import find_lead_by_any_identity
from apps.leads.state_machine import assert_preconditions, assert_valid_transition


@dataclass
class IdentityInput:
    identity_type: str
    raw_value: str
    is_verified: bool = False
    source: str = ""


@dataclass
class SourceInput:
    channel: str
    source: str = ""
    medium: str = ""
    campaign: str = ""
    campaign_id: str = ""
    adset_id: str = ""
    ad_id: str = ""
    landing_page: str = ""
    referrer: str = ""
    external_lead_id: str = ""
    captured_at: Optional[datetime] = None
    raw_payload: dict = field(default_factory=dict)


@dataclass
class ConsentInput:
    consent_type: str
    granted: bool
    channel: str = ""
    text_version: str = ""
    evidence: dict = field(default_factory=dict)


@dataclass
class CaptureLeadCommand:
    identities: list[IdentityInput]
    source: SourceInput
    profile_seed: dict = field(default_factory=dict)
    consents: list[ConsentInput] = field(default_factory=list)
    idempotency_key: str = ""
    correlation_id: uuid.UUID | None = None


def _normalize_identity(identity: IdentityInput) -> tuple[str, str]:
    if identity.identity_type == "phone" or identity.identity_type == "whatsapp":
        return identity.identity_type, normalize_phone(identity.raw_value)
    if identity.identity_type == "email":
        return identity.identity_type, normalize_email(identity.raw_value)
    if identity.identity_type == "document_hash":
        return identity.identity_type, hash_document(identity.raw_value)
    return identity.identity_type, identity.raw_value.strip()


class CaptureLeadService:
    """Captures a lead from any channel: normalizes identities, deduplicates,
    creates or consolidates the Lead, records source/consent and emits the
    corresponding events. See spec sections 9.1 and 11."""

    @transaction.atomic
    def execute(self, command: CaptureLeadCommand):
        correlation_id = command.correlation_id or uuid.uuid4()
        normalized_pairs = [_normalize_identity(i) for i in command.identities if i.raw_value]

        existing_lead, matched_by = find_lead_by_any_identity(normalized_pairs)
        matched_existing_lead = existing_lead is not None

        if existing_lead:
            lead = existing_lead
        else:
            lead = Lead.objects.create(status=LeadStatus.NEW)
            emit_lead_event(
                lead=lead,
                event_type=EventType.LEAD_CREATED,
                correlation_id=correlation_id,
                payload={"channel": command.source.channel},
            )

        self._apply_profile_seed(lead, command.profile_seed)
        self._upsert_identities(lead, command.identities, normalized_pairs, correlation_id)
        self._record_source(lead, command.source, correlation_id)
        self._record_consents(lead, command.consents, correlation_id)

        if lead.status == LeadStatus.NEW:
            self._transition(lead, LeadStatus.CAPTURED, correlation_id)
        elif matched_existing_lead:
            emit_lead_event(
                lead=lead,
                event_type=EventType.LEAD_DUPLICATE_DETECTED,
                correlation_id=correlation_id,
                payload={"matched_by": matched_by},
            )

        lead.save()

        from apps.leads.tasks import request_next_profile_question

        transaction.on_commit(lambda: request_next_profile_question.delay(str(lead.id)))

        return lead, {"matched_existing_lead": matched_existing_lead, "matched_by": [matched_by] if matched_by else []}

    def _apply_profile_seed(self, lead: Lead, profile_seed: dict):
        if not profile_seed:
            return
        for attr in ("preferred_name", "first_name", "last_name"):
            if profile_seed.get(attr):
                setattr(lead, attr, profile_seed[attr])

        from apps.profiling.services import seed_profile_from_capture

        seed_profile_from_capture(lead, profile_seed)

    def _upsert_identities(self, lead, identities, normalized_pairs, correlation_id):
        for identity, (identity_type, normalized_value) in zip(
            [i for i in identities if i.raw_value], normalized_pairs
        ):
            if not normalized_value:
                continue
            obj, created = LeadIdentity.objects.get_or_create(
                identity_type=identity_type,
                normalized_value=normalized_value,
                defaults={
                    "lead": lead,
                    "is_verified": identity.is_verified,
                    "source": identity.source,
                    "verified_at": timezone.now() if identity.is_verified else None,
                },
            )
            if created:
                if identity_type in ("phone", "whatsapp") and not lead.primary_phone:
                    lead.primary_phone = normalized_value
                if identity_type == "email" and not lead.primary_email:
                    lead.primary_email = normalized_value
                if identity_type == "document_hash":
                    lead.document_hash = normalized_value
                emit_lead_event(
                    lead=lead,
                    event_type=EventType.LEAD_IDENTITY_ADDED,
                    correlation_id=correlation_id,
                    payload={"identity_type": identity_type},
                )

    def _record_source(self, lead, source: SourceInput, correlation_id):
        if not source or not source.channel:
            return
        is_first = not lead.sources.exists()
        LeadSource.objects.create(
            lead=lead,
            channel=source.channel,
            source=source.source,
            medium=source.medium,
            campaign=source.campaign,
            campaign_id=source.campaign_id,
            adset_id=source.adset_id,
            ad_id=source.ad_id,
            landing_page=source.landing_page,
            referrer=source.referrer,
            external_lead_id=source.external_lead_id,
            first_touch=is_first,
            last_touch=True,
            captured_at=source.captured_at or timezone.now(),
            raw_payload=source.raw_payload,
        )
        lead.sources.exclude(pk=lead.sources.latest("created_at").pk).update(last_touch=False)
        emit_lead_event(
            lead=lead,
            event_type=EventType.LEAD_SOURCE_ADDED,
            correlation_id=correlation_id,
            payload={"channel": source.channel, "campaign": source.campaign},
        )

    def _record_consents(self, lead, consents, correlation_id):
        for consent in consents:
            Consent.objects.create(
                lead=lead,
                consent_type=consent.consent_type,
                granted=consent.granted,
                channel=consent.channel,
                evidence=consent.evidence,
                text_version=consent.text_version,
                granted_at=timezone.now(),
            )
            emit_lead_event(
                lead=lead,
                event_type=EventType.LEAD_CONSENT_RECORDED,
                correlation_id=correlation_id,
                payload={"consent_type": consent.consent_type, "granted": consent.granted},
            )

    def _transition(self, lead, target, correlation_id):
        TransitionLeadStatusService().execute(lead=lead, target_status=target, correlation_id=correlation_id, actor_type="system")


class TransitionLeadStatusService:
    """The only place allowed to change `Lead.status`."""

    @transaction.atomic
    def execute(self, *, lead: Lead, target_status: str, correlation_id=None, actor_type="system", actor_id="", reason=""):
        current = lead.status
        assert_valid_transition(current, target_status)
        assert_preconditions(lead, target_status)

        lead.status = target_status
        lead.version += 1
        lead.save(update_fields=["status", "version", "updated_at"])

        emit_lead_event(
            lead=lead,
            event_type=EventType.LEAD_STATUS_CHANGED,
            correlation_id=correlation_id or uuid.uuid4(),
            actor_type=actor_type,
            actor_id=actor_id,
            payload={"from": current, "to": target_status, "reason": reason},
        )
        return lead


class MergeLeadsService:
    """Merges a duplicate lead into a canonical one, preserving history.

    Policy (spec section 12): keep the oldest lead as primary unless a more
    complete/CRM-synced record exists; never auto-merge on name similarity
    alone (this service must be called explicitly, e.g. by an operator or a
    verified identity match).
    """

    @transaction.atomic
    def execute(self, *, primary: Lead, duplicate: Lead, correlation_id=None, actor_type="advisor", actor_id=""):
        if primary.id == duplicate.id:
            return primary
        correlation_id = correlation_id or uuid.uuid4()

        duplicate.identities.update(lead=primary)
        duplicate.sources.update(lead=primary)
        duplicate.consents.update(lead=primary)
        for related_name in (
            "conversations",
            "interactions",
            "rule_executions",
            "scores",
            "recommendation_runs",
            "decisions",
            "nurture_enrollments",
            "assignments",
            "appointments",
            "events",
        ):
            manager = getattr(duplicate, related_name, None)
            if manager is not None:
                manager.all().update(lead=primary)

        duplicate.merged_into = primary
        duplicate.save(update_fields=["merged_into", "updated_at"])

        emit_lead_event(
            lead=primary,
            event_type=EventType.LEAD_MERGED,
            correlation_id=correlation_id,
            actor_type=actor_type,
            actor_id=actor_id,
            payload={"duplicate_lead_id": str(duplicate.id), "role": "primary"},
        )
        emit_lead_event(
            lead=duplicate,
            event_type=EventType.LEAD_MERGED,
            correlation_id=correlation_id,
            actor_type=actor_type,
            actor_id=actor_id,
            payload={"primary_lead_id": str(primary.id), "role": "duplicate"},
        )
        return primary
