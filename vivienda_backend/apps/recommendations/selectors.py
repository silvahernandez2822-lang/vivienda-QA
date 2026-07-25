from apps.recommendations.models import RecommendationRun


def latest_recommendation_run(lead_id):
    return (
        RecommendationRun.objects.filter(lead_id=lead_id)
        .order_by("-generated_at")
        .prefetch_related("recommendations__project")
        .first()
    )
