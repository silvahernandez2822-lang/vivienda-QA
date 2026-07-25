import logging

from celery import shared_task

logger = logging.getLogger("lead_intelligence")


@shared_task(name="apps.decisions.tasks.evaluate_lead")
def evaluate_lead(lead_id: str, trigger: str = "manual"):
    from apps.decisions.services import EvaluateLeadService

    decision = EvaluateLeadService().execute(lead_id, trigger=trigger)
    logger.info("lead.decision_made", extra={"lead_id": lead_id})
    return {"lead_id": lead_id, "decision_id": str(decision.id), "decision_type": decision.decision_type}


@shared_task(name="apps.decisions.tasks.decide_next_best_action")
def decide_next_best_action(lead_id: str):
    return evaluate_lead(lead_id, trigger="next_best_action_request")


@shared_task(name="apps.decisions.tasks.execute_decision")
def execute_decision(decision_id: str):
    """Executes the side effects of a Decision asynchronously (spec 9.3.6)."""
    from apps.decisions.models import Decision

    decision = Decision.objects.select_related("lead").get(id=decision_id)
    handler = _HANDLERS.get(decision.decision_type)
    if handler:
        handler(decision)
    decision.status = Decision.Status.EXECUTED if decision.status == Decision.Status.ACTIVE else decision.status
    decision.save(update_fields=["status", "updated_at"])
    return {"decision_id": decision_id, "decision_type": decision.decision_type}


def _handle_send_to_advisor(decision):
    from apps.assignments.tasks import assign_advisor

    assign_advisor.delay(str(decision.lead_id))


def _handle_enroll_nurture(decision):
    from apps.nurturing.tasks import enroll_nurture_flow

    segment_code = None
    for code in decision.reason_codes:
        if code.startswith("SEGMENT_"):
            segment_code = code.replace("SEGMENT_", "").lower()
            break
    enroll_nurture_flow.delay(str(decision.lead_id), segment_code or "missing_information")


def _handle_reprofile_later(decision):
    from datetime import timedelta

    from django.utils import timezone

    lead = decision.lead
    lead.next_action_at = timezone.now() + timedelta(days=7)
    lead.save(update_fields=["next_action_at", "updated_at"])


_HANDLERS = {
    "send_to_advisor": _handle_send_to_advisor,
    "enroll_nurture": _handle_enroll_nurture,
    "reprofile_later": _handle_reprofile_later,
}
