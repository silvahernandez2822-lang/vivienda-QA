from rest_framework.generics import get_object_or_404
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.common.permissions import user_has_role
from apps.decisions.api.serializers import DecisionSerializer, OverrideDecisionSerializer
from apps.decisions.models import Decision
from apps.decisions.selectors import current_decision_for_lead, decisions_for_lead
from apps.decisions.services import OverrideDecisionService
from apps.decisions.tasks import evaluate_lead, execute_decision as execute_decision_task
from apps.leads.models import Lead


class EvaluateDecisionView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, lead_id):
        get_object_or_404(Lead, id=lead_id)
        result = evaluate_lead.apply(args=[str(lead_id)], kwargs={"trigger": "manual_evaluate"}).get()
        decision = Decision.objects.get(id=result["decision_id"])
        return Response(DecisionSerializer(decision).data)


class LeadDecisionListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, lead_id):
        decisions = decisions_for_lead(lead_id)
        return Response(DecisionSerializer(decisions, many=True).data)


class CurrentDecisionView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, lead_id):
        decision = current_decision_for_lead(lead_id)
        if not decision:
            return Response({"detail": "No active decision."}, status=404)
        return Response(DecisionSerializer(decision).data)


class ExecuteDecisionView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, lead_id, decision_id):
        decision = get_object_or_404(Decision, id=decision_id, lead_id=lead_id)
        execute_decision_task.apply(args=[str(decision.id)]).get()
        decision.refresh_from_db()
        return Response(DecisionSerializer(decision).data)


class OverrideDecisionView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, lead_id, decision_id):
        if not user_has_role(request.user, "admin", "operations_manager", "sales_manager", "advisor"):
            return Response({"detail": "Not authorized to override decisions."}, status=403)
        decision = get_object_or_404(Decision, id=decision_id, lead_id=lead_id)
        serializer = OverrideDecisionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        new_decision = OverrideDecisionService().execute(
            decision=decision,
            user=request.user,
            new_next_action=serializer.validated_data["new_next_action"],
            reason=serializer.validated_data["reason"],
        )
        return Response(DecisionSerializer(new_decision).data)
