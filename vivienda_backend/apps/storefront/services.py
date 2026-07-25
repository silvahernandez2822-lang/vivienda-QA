"""Orchestration layer for the public storefront (customer acquisition
website + AI chat). This module is the *only* place allowed to bridge the
public, unauthenticated chat experience with the platform's real business
logic — it never bypasses it: identities go through the same normalization
used by every other channel, profile answers go through
`apps.profiling.services.record_profile_answer` (which itself drives the
state machine, completeness, and — once profiled — the rules/scoring/
recommendation/decision engines), and the decision/assignment side effects
run through the existing services untouched.

Flow per spec:
  1. First interaction -> create a minimal Lead immediately (phone/identity
     may still be unknown) + start a Conversation. Never recreate a lead for
     the same conversation afterwards — always update.
  2. Every subsequent customer message -> log it, ask the AI advisor for a
     natural reply + hidden structured extraction, apply whatever new facts
     were extracted to the Lead/Profile, and let the existing engines react
     automatically (already wired for synchronous/eager execution in local
     dev via `CELERY_TASK_ALWAYS_EAGER`).
  3. The response returned to the frontend only ever contains the reply
     text + minimal safe status — never scores, rules, decisions or
     internal IDs beyond what the frontend needs to keep the conversation
     going.
"""
import uuid

from django.db import transaction
from django.utils import timezone

from apps.common.exceptions import DomainError
from apps.common.normalization import hash_document, normalize_email, normalize_phone
from apps.conversations.models import Conversation
from apps.conversations.services import record_message, start_conversation
from apps.events.enums import EventType
from apps.events.services import emit_lead_event
from apps.leads.enums import IdentityType
from apps.leads.models import Lead, LeadIdentity
from apps.leads.services import CaptureLeadCommand, CaptureLeadService, SourceInput
from apps.profiling.questions import QUESTION_BANK
from apps.profiling.services import get_or_create_profile, record_profile_answer
from apps.projects.selectors import project_by_slug
from apps.storefront import ai

FIELD_NAME_TO_QUESTION_CODE = {q["field_name"]: q["code"] for q in QUESTION_BANK if q["field_name"] != "__consent__"}

# Extraction keys that identify the *person*, not the profile — handled
# directly against Lead/LeadIdentity instead of going through
# `record_profile_answer` (which is profile-only).
IDENTITY_KEYS = {"cedula", "full_name", "phone", "email"}

# Approximate Colombian minimum wage (SMLV), used only as a deterministic
# safety net to derive the required `income_range` bucket when the customer
# gave an exact peso figure but the AI only extracted
# `monthly_household_income` (the bucket is one of `apps.profiling`'s
# critical fields, the exact amount is not).
_SMLV_APPROX = 1_300_000


def _derive_income_range(monthly_income: float) -> str:
    smlv = monthly_income / _SMLV_APPROX
    if smlv <= 2:
        return "up_to_2_smlv"
    if smlv <= 4:
        return "2_4_smlv"
    if smlv <= 8:
        return "4_8_smlv"
    return "over_8_smlv"


class ConversationNotFoundError(DomainError):
    error_code = "conversation-not-found"
    title = "Conversation not found"
    status_code = 404


def _project_public_dict(project) -> dict | None:
    if not project:
        return None
    return {
        "id": str(project.id),
        "slug": project.slug,
        "name": project.name,
        "city": project.city,
        "description": project.description,
    }


def _known_profile_snapshot(lead) -> dict:
    profile = getattr(lead, "profile", None)
    snapshot = {
        "full_name": lead.full_name or lead.preferred_name,
        "phone": lead.primary_phone,
        "email": lead.primary_email,
        "cedula_registrada": bool(lead.document_hash),
    }
    if profile:
        for field_name in FIELD_NAME_TO_QUESTION_CODE:
            value = getattr(profile, field_name, None)
            if value not in (None, "", []):
                snapshot[field_name] = value
        snapshot["contact_consent"] = lead.consents.filter(
            consent_type="marketing_contact", granted=True, revoked_at__isnull=True
        ).exists()
    return snapshot


@transaction.atomic
def start_chat(*, project_slug: str | None, utm: dict | None = None) -> dict:
    utm = utm or {}
    project = project_by_slug(project_slug) if project_slug else None

    command = CaptureLeadCommand(
        identities=[],
        source=SourceInput(
            channel="landing",
            source="public_website_chat",
            medium=utm.get("utm_medium", ""),
            campaign=project.code if project else utm.get("utm_campaign", ""),
            landing_page=utm.get("landing_page", ""),
            referrer=utm.get("referrer", ""),
        ),
        profile_seed={"interested_project_code": project.code} if project else {},
        correlation_id=uuid.uuid4(),
    )
    lead, _ = CaptureLeadService().execute(command)

    conversation = start_conversation(
        lead,
        channel="web_chat",
        context={"project_slug": project_slug or ""},
    )

    greeting = ai.generate_greeting(project=_project_public_dict(project))
    message = record_message(conversation, direction="outbound", sender_type="bot", content=greeting)

    return {
        "lead_id": str(lead.id),
        "conversation_id": str(conversation.id),
        "message": {
            "id": str(message.id),
            "direction": "outbound",
            "sender_type": "bot",
            "content": greeting,
            "sent_at": message.sent_at,
        },
    }


def _get_conversation(conversation_id) -> Conversation:
    conversation = (
        Conversation.objects.select_related("lead", "lead__profile").filter(id=conversation_id).first()
    )
    if not conversation:
        raise ConversationNotFoundError(detail="La conversación no existe o ya expiró.")
    return conversation


def _apply_identity_updates(lead: Lead, extracted: dict, correlation_id) -> None:
    changed_lead_fields = []

    full_name = extracted.get("full_name")
    if full_name and full_name.strip() and lead.full_name != full_name.strip():
        parts = full_name.strip().split(maxsplit=1)
        lead.first_name = parts[0]
        lead.last_name = parts[1] if len(parts) > 1 else lead.last_name
        lead.preferred_name = parts[0]
        changed_lead_fields += ["first_name", "last_name", "preferred_name"]

    identity_specs = []
    if extracted.get("phone"):
        identity_specs.append((IdentityType.PHONE, normalize_phone(extracted["phone"]), "primary_phone"))
    if extracted.get("email"):
        identity_specs.append((IdentityType.EMAIL, normalize_email(extracted["email"]), "primary_email"))
    if extracted.get("cedula"):
        identity_specs.append((IdentityType.DOCUMENT_HASH, hash_document(extracted["cedula"]), "document_hash"))

    for identity_type, normalized_value, lead_attr in identity_specs:
        if not normalized_value:
            continue
        _, created = LeadIdentity.objects.get_or_create(
            identity_type=identity_type,
            normalized_value=normalized_value,
            defaults={"lead": lead, "source": "storefront_chat"},
        )
        if created:
            setattr(lead, lead_attr, normalized_value)
            changed_lead_fields.append(lead_attr)
            emit_lead_event(
                lead=lead,
                event_type=EventType.LEAD_IDENTITY_ADDED,
                correlation_id=correlation_id,
                payload={"identity_type": identity_type, "source": "storefront_chat"},
            )

    if changed_lead_fields:
        lead.save(update_fields=list(dict.fromkeys(changed_lead_fields)) + ["updated_at"])


def _apply_profile_updates(lead: Lead, conversation: Conversation, extracted: dict, correlation_id) -> None:
    profile = get_or_create_profile(lead)

    income_amount = extracted.get("monthly_household_income") or profile.monthly_household_income
    if income_amount and not extracted.get("income_range") and not profile.income_range:
        extracted["income_range"] = _derive_income_range(float(income_amount))

    # `credit_status == "preapproved"` implies `has_preapproval=True`, a
    # separate boolean the scoring engine actually reads.
    if extracted.get("credit_status") == "preapproved":
        profile.has_preapproval = True
        profile.save(update_fields=["has_preapproval"])

    if "contact_consent" in extracted:
        record_profile_answer(
            lead,
            question_code="contact_consent",
            structured_value=bool(extracted["contact_consent"]),
            source="web",
            conversation_id=conversation.id,
            correlation_id=correlation_id,
        )

    if "desired_location" in extracted and extracted["desired_location"]:
        merged = list(profile.desired_location or [])
        if extracted["desired_location"] not in merged:
            merged.append(extracted["desired_location"])
        record_profile_answer(
            lead,
            question_code="preferred_location",
            structured_value=merged,
            source="web",
            conversation_id=conversation.id,
            correlation_id=correlation_id,
        )

    for field_name, question_code in FIELD_NAME_TO_QUESTION_CODE.items():
        if field_name == "desired_location" or field_name not in extracted:
            continue
        value = extracted[field_name]
        if value in (None, ""):
            continue
        record_profile_answer(
            lead,
            question_code=question_code,
            structured_value=value,
            source="web",
            conversation_id=conversation.id,
            correlation_id=correlation_id,
        )


def _public_reply_meta(lead: Lead) -> dict:
    """Only ever exposes customer-safe, non-technical state to the public
    frontend — never scores, decisions, rule outcomes or internal IDs."""
    profile = getattr(lead, "profile", None)
    return {
        "profile_completeness": float(profile.completeness_percentage) if profile else 0.0,
        "reached_advisor_stage": lead.status in ("sales_ready", "assigned", "appointment_scheduled", "visited", "negotiation", "won"),
    }


@transaction.atomic
def post_message(*, conversation_id, text: str) -> dict:
    conversation = _get_conversation(conversation_id)
    lead = conversation.lead
    correlation_id = uuid.uuid4()

    record_message(conversation, direction="inbound", sender_type="lead", content=text)

    history = [
        {"role": "assistant" if m.sender_type == "bot" else "user", "content": m.content}
        for m in conversation.messages.order_by("sent_at")
        if m.content
    ][-20:]

    project = None
    project_slug = (conversation.context or {}).get("project_slug")
    if project_slug:
        project = project_by_slug(project_slug)

    known_profile = _known_profile_snapshot(lead)
    reply_text, extracted = ai.advisor_turn(
        lead=lead,
        history=history,
        project=_project_public_dict(project),
        known_profile=known_profile,
    )

    identity_extracted = {k: v for k, v in extracted.items() if k in IDENTITY_KEYS}
    profile_extracted = {k: v for k, v in extracted.items() if k not in IDENTITY_KEYS}

    if identity_extracted:
        _apply_identity_updates(lead, identity_extracted, correlation_id)
    # Always run this (even with an empty dict): it also derives
    # `income_range` from a previously-known `monthly_household_income`
    # when the model didn't restate it in the current turn.
    _apply_profile_updates(lead, conversation, profile_extracted, correlation_id)

    reply_message = record_message(conversation, direction="outbound", sender_type="bot", content=reply_text)

    lead.refresh_from_db()

    return {
        "message": {
            "id": str(reply_message.id),
            "direction": "outbound",
            "sender_type": "bot",
            "content": reply_text,
            "sent_at": reply_message.sent_at,
        },
        **_public_reply_meta(lead),
    }
