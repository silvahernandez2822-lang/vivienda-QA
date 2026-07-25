from apps.scoring.models import LeadScore


def latest_score_for_lead(lead_id):
    return LeadScore.objects.filter(lead_id=lead_id).order_by("-calculated_at").first()
