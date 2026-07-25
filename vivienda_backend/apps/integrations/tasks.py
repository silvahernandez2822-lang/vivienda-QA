from celery import shared_task


@shared_task(name="apps.integrations.tasks.sync_lead_to_crm")
def sync_lead_to_crm(lead_id: str):
    from apps.integrations.services import sync_lead_to_external_crm

    return sync_lead_to_external_crm(lead_id)


@shared_task(name="apps.integrations.tasks.verify_affiliation_task")
def verify_affiliation_task(lead_id: str):
    from apps.integrations.services import verify_affiliation
    from apps.leads.models import Lead

    lead = Lead.objects.select_related("profile").get(id=lead_id)
    return verify_affiliation(lead)
