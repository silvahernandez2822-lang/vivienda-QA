from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.common.permissions import IsBusinessAdmin
from apps.leads.models import Lead
from apps.leads.timeline import build_lead_snapshot
from apps.rules.api.serializers import (
    EvaluateRulesRequestSerializer,
    RuleDefinitionSerializer,
    RuleExecutionSerializer,
)
from apps.rules.engine import rule_engine
from apps.rules.models import RuleDefinition, RuleExecution


class RuleDefinitionViewSet(viewsets.ModelViewSet):
    queryset = RuleDefinition.objects.all()
    serializer_class = RuleDefinitionSerializer
    permission_classes = [IsBusinessAdmin]

    @action(detail=True, methods=["post"], url_path="activate")
    def activate(self, request, pk=None):
        rule = self.get_object()
        rule.active = True
        rule.save(update_fields=["active", "updated_at"])
        return Response(RuleDefinitionSerializer(rule).data)

    @action(detail=True, methods=["post"], url_path="deactivate")
    def deactivate(self, request, pk=None):
        rule = self.get_object()
        rule.active = False
        rule.save(update_fields=["active", "updated_at"])
        return Response(RuleDefinitionSerializer(rule).data)


class EvaluateRulesView(APIView):
    permission_classes = [IsBusinessAdmin]

    def post(self, request):
        serializer = EvaluateRulesRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        lead = Lead.objects.select_related("profile").get(id=serializer.validated_data["lead_id"])
        snapshot = build_lead_snapshot(lead)
        result = rule_engine.evaluate(lead, snapshot)
        return Response(
            {
                "matched_rules": result.matched_rules,
                "score_delta": result.score_delta,
                "decisions": result.decisions,
                "blockers": result.blockers,
                "reason_codes": result.reason_codes,
                "segments": result.segments,
                "hard_block": result.hard_block,
            }
        )


class LeadRuleExecutionListView(viewsets.ReadOnlyModelViewSet):
    serializer_class = RuleExecutionSerializer

    def get_queryset(self):
        return RuleExecution.objects.filter(lead_id=self.kwargs["lead_id"]).select_related("rule")
