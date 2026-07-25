from django.utils import timezone
from rest_framework.generics import get_object_or_404
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.leads.models import Lead
from apps.recommendations.api.serializers import ProjectRecommendationSerializer, RecommendationRunSerializer
from apps.recommendations.models import ProjectRecommendation
from apps.recommendations.selectors import latest_recommendation_run
from apps.recommendations.tasks import generate_project_recommendations


class GenerateRecommendationsView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, lead_id):
        get_object_or_404(Lead, id=lead_id)
        generate_project_recommendations.apply(args=[str(lead_id)]).get()
        run = latest_recommendation_run(lead_id)
        return Response(RecommendationRunSerializer(run).data)


class LatestRecommendationsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, lead_id):
        run = latest_recommendation_run(lead_id)
        if not run:
            return Response({"detail": "No recommendations generated yet."}, status=404)
        return Response(RecommendationRunSerializer(run).data)


class SelectRecommendationView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, lead_id, recommendation_id):
        recommendation = get_object_or_404(ProjectRecommendation, id=recommendation_id, run__lead_id=lead_id)
        lead = recommendation.run.lead
        profile = getattr(lead, "profile", None)
        if profile:
            profile.interested_project = recommendation.project
            profile.save(update_fields=["interested_project", "updated_at"])
        return Response(ProjectRecommendationSerializer(recommendation).data)


class RejectRecommendationView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, lead_id, recommendation_id):
        recommendation = get_object_or_404(ProjectRecommendation, id=recommendation_id, run__lead_id=lead_id)
        recommendation.eligible = False
        recommendation.blockers = list(recommendation.blockers) + ["rejected_by_lead_or_advisor"]
        recommendation.expires_at = timezone.now()
        recommendation.save(update_fields=["eligible", "blockers", "expires_at", "updated_at"])
        return Response(ProjectRecommendationSerializer(recommendation).data)
