from apps.decisions.models import Decision


def current_decision_for_lead(lead_id):
    return Decision.objects.filter(lead_id=lead_id, status=Decision.Status.ACTIVE).order_by("-created_at").first()


def decisions_for_lead(lead_id):
    return Decision.objects.filter(lead_id=lead_id).order_by("-created_at")
