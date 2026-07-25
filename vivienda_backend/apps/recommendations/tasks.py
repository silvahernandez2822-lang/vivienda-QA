from celery import shared_task


@shared_task(name="apps.recommendations.tasks.generate_project_recommendations")
def generate_project_recommendations(lead_id: str):
    from apps.leads.models import Lead
    from apps.leads.timeline import build_lead_snapshot
    from apps.recommendations.engine import recommender
    from apps.rules.engine import rule_engine

    lead = Lead.objects.select_related("profile").get(id=lead_id)
    snapshot = build_lead_snapshot(lead)
    rule_result = rule_engine.evaluate(lead, snapshot, persist=False)
    run = recommender.generate(lead=lead, snapshot=snapshot, rule_result=rule_result)
    return {"run_id": str(run.id), "recommendations": run.recommendations.count()}
