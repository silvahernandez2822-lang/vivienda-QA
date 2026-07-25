import logging

from celery import shared_task

logger = logging.getLogger("lead_intelligence")


@shared_task(name="apps.assignments.tasks.assign_advisor", bind=True, max_retries=3, default_retry_delay=30)
def assign_advisor(self, lead_id: str):
    from apps.assignments.services import NoAvailableAdvisorError, assign_best_advisor
    from apps.leads.models import Lead

    lead = Lead.objects.select_related("profile").get(id=lead_id)
    try:
        assignment = assign_best_advisor(lead)
    except NoAvailableAdvisorError as exc:
        logger.warning("assignment.no_advisor_available", extra={"lead_id": lead_id})
        raise self.retry(exc=exc)
    return {"assignment_id": str(assignment.id), "advisor_id": str(assignment.advisor_id)}
