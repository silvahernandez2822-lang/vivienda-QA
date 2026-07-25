from datetime import timedelta

from django.db import transaction
from django.utils import timezone

from apps.events.enums import EventType
from apps.events.services import emit_lead_event
from apps.leads.enums import LeadStatus
from apps.leads.services import TransitionLeadStatusService
from apps.nurturing.models import NurtureEnrollment, NurtureSegment, NurtureStep

DEFAULT_CADENCE_DAYS = [1, 3, 7, 14, 30]


@transaction.atomic
def enroll_lead(lead, segment_code: str, *, context: dict | None = None, correlation_id=None):
    segment, _ = NurtureSegment.objects.get_or_create(
        code=segment_code, defaults={"name": segment_code.replace("_", " ").title()}
    )

    NurtureEnrollment.objects.filter(lead=lead, status="active").update(
        status="superseded", exited_at=timezone.now(), exit_reason="new_enrollment"
    )

    enrollment = NurtureEnrollment.objects.create(
        lead=lead,
        segment=segment,
        status="active",
        enrolled_at=timezone.now(),
        next_step_at=timezone.now() + timedelta(days=DEFAULT_CADENCE_DAYS[0]),
        context=context or {},
    )

    for sequence, offset in enumerate(DEFAULT_CADENCE_DAYS, start=1):
        NurtureStep.objects.create(
            enrollment=enrollment,
            sequence=sequence,
            action_type="message",
            channel="whatsapp",
            template_code=f"{segment_code}_step_{sequence}",
            scheduled_at=timezone.now() + timedelta(days=offset),
        )

    if lead.status not in (LeadStatus.NURTURING,):
        TransitionLeadStatusService().execute(
            lead=lead, target_status=LeadStatus.NURTURING, correlation_id=correlation_id, reason=f"enrolled:{segment_code}"
        )

    lead.next_action_at = enrollment.next_step_at
    lead.save(update_fields=["next_action_at", "updated_at"])

    emit_lead_event(
        lead=lead,
        event_type=EventType.LEAD_NURTURE_ENROLLED,
        correlation_id=correlation_id,
        payload={"segment": segment_code, "enrollment_id": str(enrollment.id)},
    )
    return enrollment


def pause_enrollment(enrollment: NurtureEnrollment):
    enrollment.status = "paused"
    enrollment.save(update_fields=["status", "updated_at"])
    return enrollment


def resume_enrollment(enrollment: NurtureEnrollment):
    enrollment.status = "active"
    enrollment.save(update_fields=["status", "updated_at"])
    return enrollment


def exit_enrollment(enrollment: NurtureEnrollment, *, reason: str):
    enrollment.status = "exited"
    enrollment.exited_at = timezone.now()
    enrollment.exit_reason = reason
    enrollment.save(update_fields=["status", "exited_at", "exit_reason", "updated_at"])
    return enrollment


def execute_step(step: NurtureStep):
    """Executes a single due nurture step via the messaging adapter. Every
    flow must lead to a re-evaluation, not just content delivery (spec 7.13)."""
    from apps.integrations.adapters import get_messaging_adapter

    adapter = get_messaging_adapter()
    lead = step.enrollment.lead
    recipient = lead.primary_phone or lead.primary_email or ""
    send_result = adapter.send_message(recipient, step.template_code, context=step.enrollment.context)

    step.executed_at = timezone.now()
    step.status = "sent" if send_result.get("success") else "failed"
    step.result = send_result
    step.save(update_fields=["executed_at", "status", "result", "updated_at"])

    emit_lead_event(
        lead=lead,
        event_type=EventType.LEAD_NURTURE_STEP_COMPLETED,
        payload={"step_id": str(step.id), "sequence": step.sequence, "status": step.status},
    )

    next_step = step.enrollment.steps.filter(sequence__gt=step.sequence, status="pending").order_by("sequence").first()
    step.enrollment.next_step_at = next_step.scheduled_at if next_step else None
    step.enrollment.save(update_fields=["next_step_at", "updated_at"])

    if not next_step:
        from apps.decisions.tasks import evaluate_lead

        transaction.on_commit(lambda: evaluate_lead.delay(str(lead.id), trigger="nurture_cycle_completed"))

    return step
