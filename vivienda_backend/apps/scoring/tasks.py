from celery import shared_task


@shared_task(name="apps.scoring.tasks.calculate_lead_score")
def calculate_lead_score(lead_id: str, trigger: str = "manual"):
    from apps.leads.models import Lead
    from apps.leads.timeline import build_lead_snapshot
    from apps.rules.engine import rule_engine
    from apps.scoring.engine import score_engine

    lead = Lead.objects.select_related("profile").get(id=lead_id)
    snapshot = build_lead_snapshot(lead)
    rule_result = rule_engine.evaluate(lead, snapshot)
    result = score_engine.calculate(lead, snapshot, rule_result, trigger)

    lead.current_score = result.score
    lead.current_score_grade = result.grade
    lead.save(update_fields=["current_score", "current_score_grade", "updated_at"])

    return {"lead_id": lead_id, "score": result.score, "grade": result.grade}
