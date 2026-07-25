from rest_framework import viewsets
from rest_framework.generics import get_object_or_404
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.selectors import active_advisors
from apps.assignments.api.serializers import AdvisorSerializer, AssignmentSerializer
from apps.assignments.models import Assignment
from apps.assignments.services import accept_assignment, assign_best_advisor, complete_assignment, reassign
from apps.leads.models import Lead


class AdvisorViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = active_advisors()
    serializer_class = AdvisorSerializer
    permission_classes = [IsAuthenticated]


class AdvisorAvailabilityView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, advisor_id):
        from apps.appointments.selectors import advisor_availability

        date = request.query_params.get("date")
        return Response(advisor_availability(advisor_id, date))


class LeadAssignmentListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, lead_id):
        assignments = Assignment.objects.filter(lead_id=lead_id).order_by("-assigned_at")
        return Response(AssignmentSerializer(assignments, many=True).data)

    def post(self, request, lead_id):
        lead = get_object_or_404(Lead, id=lead_id)
        assignment = assign_best_advisor(lead)
        return Response(AssignmentSerializer(assignment).data, status=201)


class AcceptAssignmentView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, assignment_id):
        assignment = get_object_or_404(Assignment, id=assignment_id)
        accept_assignment(assignment)
        return Response(AssignmentSerializer(assignment).data)


class CompleteAssignmentView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, assignment_id):
        assignment = get_object_or_404(Assignment, id=assignment_id)
        complete_assignment(assignment)
        return Response(AssignmentSerializer(assignment).data)


class ReassignAssignmentView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, assignment_id):
        assignment = get_object_or_404(Assignment, id=assignment_id)
        new_assignment = reassign(assignment)
        return Response(AssignmentSerializer(new_assignment).data, status=201)
