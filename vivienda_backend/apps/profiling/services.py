import uuid

from django.db import transaction
from django.utils import timezone

from apps.events.enums import EventType
from apps.events.services import emit_lead_event
from apps.profiling.models import LeadProfile, LeadProfileField
from apps.profiling.questions import CRITICAL_FIELDS, QUESTION_BANK, question_by_code
from apps.profiling.selectors import missing_questions


def get_or_create_profile(lead) -> LeadProfile:
    profile, _ = LeadProfile.objects.get_or_create(lead=lead)
    # Keep `lead.profile`'s reverse-relation cache in sync: without this, a
    # `lead` instance that already cached a (now stale) profile — e.g. via
    # `select_related("profile")`, or from this same function's first-ever
    # call — would keep returning outdated data on every later `lead.profile`
    # access in the same request, even though the DB row is correctly
    # updated here.
    lead._state.fields_cache["profile"] = profile
    return profile


def seed_profile_from_capture(lead, profile_seed: dict):
    """Applies whatever profile data a channel sends at capture time
    (spec 10.3 capture payload `profile` block), recording provenance as
    `channel_payload` with full confidence."""
    if not profile_seed:
        return
    profile = get_or_create_profile(lead)

    field_map = {
        "affiliation_status": "affiliation_status",
        "interested_project_code": None,  # resolved separately below
        "city": "city",
        "max_budget": "max_budget",
    }
    changed_fields = []
    for key, field_name in field_map.items():
        if field_name and profile_seed.get(key) is not None:
            setattr(profile, field_name, profile_seed[key])
            changed_fields.append(field_name)
            _record_profile_field(lead, field_name, profile_seed[key], source_type="channel_payload")

    project_code = profile_seed.get("interested_project_code")
    if project_code:
        from apps.projects.selectors import project_by_code

        project = project_by_code(project_code)
        if project:
            profile.interested_project = project
            changed_fields.append("interested_project")

    if changed_fields:
        profile.save()
        recalculate_completeness(lead)


def _record_profile_field(lead, field_name, value, *, source_type, source_reference="", confidence=1, is_inferred=False):
    return LeadProfileField.objects.create(
        lead=lead,
        field_name=field_name,
        value=value,
        source_type=source_type,
        source_reference=source_reference,
        confidence=confidence,
        is_inferred=is_inferred,
        valid_from=timezone.now(),
    )


@transaction.atomic
def record_profile_answer(
    lead,
    *,
    question_code: str,
    structured_value,
    source: str = "lead_answer",
    confidence: float = 1.0,
    conversation_id=None,
    message_id=None,
    correlation_id=None,
):
    question = question_by_code(question_code)
    if question is None:
        from apps.common.exceptions import DomainError

        raise DomainError(detail=f"Unknown question_code '{question_code}'.")

    field_name = question["field_name"]
    field_record = _record_profile_field(
        lead,
        field_name,
        structured_value,
        source_type="lead_answer" if source in ("whatsapp", "landing", "web", "lead_answer") else source,
        source_reference=str(conversation_id or message_id or ""),
        confidence=confidence,
    )

    if field_name == "__consent__":
        from apps.leads.models import Consent

        Consent.objects.create(
            lead=lead,
            consent_type="marketing_contact",
            granted=bool(structured_value),
            channel=source,
            granted_at=timezone.now(),
        )
    else:
        profile = get_or_create_profile(lead)
        setattr(profile, field_name, structured_value)
        profile.last_profiled_at = timezone.now()
        profile.save()

    emit_lead_event(
        lead=lead,
        event_type=EventType.LEAD_PROFILE_FIELD_RECORDED,
        correlation_id=correlation_id or uuid.uuid4(),
        payload={"field_name": field_name, "question_code": question_code, "source": source},
    )

    completeness = recalculate_completeness(lead, correlation_id=correlation_id)

    from apps.leads.enums import LeadStatus
    from apps.leads.services import TransitionLeadStatusService

    if lead.status == LeadStatus.NEW or lead.status == LeadStatus.CAPTURED:
        TransitionLeadStatusService().execute(lead=lead, target_status=LeadStatus.PROFILING, correlation_id=correlation_id)

    if completeness >= 100 and lead.status not in (LeadStatus.PROFILED,):
        _complete_profiling(lead, correlation_id)

    return field_record


def _complete_profiling(lead, correlation_id=None):
    from apps.leads.enums import LeadStatus
    from apps.leads.services import TransitionLeadStatusService

    TransitionLeadStatusService().execute(
        lead=lead, target_status=LeadStatus.PROFILED, correlation_id=correlation_id, reason="profile_complete"
    )
    emit_lead_event(lead=lead, event_type=EventType.LEAD_PROFILE_COMPLETED, correlation_id=correlation_id or uuid.uuid4())

    from apps.decisions.tasks import evaluate_lead

    transaction.on_commit(lambda: evaluate_lead.delay(str(lead.id), trigger="profile_completed"))


def recalculate_completeness(lead, correlation_id=None) -> float:
    profile = get_or_create_profile(lead)
    total = len(CRITICAL_FIELDS)
    filled = 0
    for field_name in CRITICAL_FIELDS:
        if field_name == "__consent__":
            if lead.consents.filter(consent_type="marketing_contact", granted=True, revoked_at__isnull=True).exists():
                filled += 1
            continue
        value = getattr(profile, field_name, None)
        if value not in (None, "", []):
            filled += 1

    percentage = round((filled / total) * 100, 2) if total else 0
    profile.completeness_percentage = percentage
    profile.save(update_fields=["completeness_percentage"])
    return percentage


def compute_next_question(lead_id) -> dict:
    from apps.leads.models import Lead

    lead = Lead.objects.select_related("profile").get(id=lead_id)
    remaining = missing_questions(lead)
    if not remaining:
        return {"question": None, "reason": "El perfil ya cuenta con todos los datos mínimos.", "remaining_critical_fields": 0}

    next_question = remaining[0]
    return {
        "question": {
            "code": next_question["code"],
            "text": next_question["text"],
            "type": next_question["type"],
            "options": next_question.get("options", []),
        },
        "reason": next_question["reason"],
        "remaining_critical_fields": len(remaining) - 1,
    }


def verify_profile_field(field: LeadProfileField, *, verified_by):
    field.is_verified = True
    field.verified_by = verified_by
    field.save(update_fields=["is_verified", "verified_by", "updated_at"])
    return field
