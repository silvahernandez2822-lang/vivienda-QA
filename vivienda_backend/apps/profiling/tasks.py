from celery import shared_task


@shared_task(name="apps.profiling.tasks.recalculate_profile_completeness")
def recalculate_profile_completeness(lead_id: str):
    from apps.leads.models import Lead
    from apps.profiling.services import recalculate_completeness

    lead = Lead.objects.get(id=lead_id)
    return {"lead_id": lead_id, "completeness_percentage": float(recalculate_completeness(lead))}
