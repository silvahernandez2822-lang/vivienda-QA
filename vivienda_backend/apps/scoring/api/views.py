from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.generics import get_object_or_404
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.common.permissions import IsBusinessAdmin
from apps.leads.models import Lead
from apps.scoring.api.serializers import LeadScoreSerializer, ScoreModelSerializer
from apps.scoring.models import LeadScore, ScoreModel
from apps.scoring.selectors import latest_score_for_lead
from apps.scoring.tasks import calculate_lead_score


class CalculateScoreView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, lead_id):
        get_object_or_404(Lead, id=lead_id)
        result = calculate_lead_score.apply(args=[str(lead_id), request.data.get("trigger", "manual")]).get()
        score = latest_score_for_lead(lead_id)
        return Response(LeadScoreSerializer(score).data if score else result)


class LeadScoreListView(viewsets.ReadOnlyModelViewSet):
    serializer_class = LeadScoreSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return LeadScore.objects.filter(lead_id=self.kwargs["lead_id"]).prefetch_related("factors")


class LatestLeadScoreView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, lead_id):
        score = latest_score_for_lead(lead_id)
        if not score:
            return Response({"detail": "No score calculated yet."}, status=404)
        return Response(LeadScoreSerializer(score).data)


class ScoreModelViewSet(viewsets.ModelViewSet):
    queryset = ScoreModel.objects.all()
    serializer_class = ScoreModelSerializer
    permission_classes = [IsBusinessAdmin]

    @action(detail=True, methods=["post"], url_path="activate")
    def activate(self, request, pk=None):
        target = self.get_object()
        ScoreModel.objects.exclude(pk=target.pk).update(active=False)
        target.active = True
        target.save(update_fields=["active", "updated_at"])
        return Response(ScoreModelSerializer(target).data)

    @action(detail=True, methods=["post"], url_path="simulate")
    def simulate(self, request, pk=None):
        """Simulates the model against a lead without persisting a new score."""
        from apps.leads.timeline import build_lead_snapshot
        from apps.rules.engine import rule_engine
        from apps.scoring.engine import ScoreEngine

        lead = get_object_or_404(Lead, id=request.data.get("lead_id"))
        snapshot = build_lead_snapshot(lead)
        rule_result = rule_engine.evaluate(lead, snapshot, persist=False)
        result = ScoreEngine().calculate(lead, snapshot, rule_result, trigger="simulation", persist=False)
        return Response(
            {
                "score": result.score,
                "grade": result.grade,
                "factors": [
                    {"code": f.code, "label": f.label, "contribution": f.contribution, "explanation": f.explanation}
                    for f in result.factors
                ],
            }
        )
