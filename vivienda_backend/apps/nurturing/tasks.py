from celery import shared_task


@shared_task(name="apps.nurturing.tasks.enroll_nurture_flow")
def enroll_nurture_flow(lead_id: str, segment_code: str):
    from apps.leads.models import Lead
    from apps.nurturing.services import enroll_lead

    lead = Lead.objects.get(id=lead_id)
    enrollment = enroll_lead(lead, segment_code)
    return {"enrollment_id": str(enrollment.id), "segment": segment_code}


@shared_task(name="apps.nurturing.tasks.execute_due_nurture_steps")
def execute_due_nurture_steps():
    from apps.nurturing.selectors import due_steps
    from apps.nurturing.services import execute_step

    count = 0
    for step in due_steps():
        execute_step(step)
        count += 1
    return {"executed": count}
