from rest_framework import viewsets
from rest_framework.generics import get_object_or_404
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.leads.enums import LeadStatus
from apps.leads.models import Lead
from apps.leads.services import TransitionLeadStatusService
from apps.nurturing.api.serializers import (
    EnrollNurtureRequestSerializer,
    ExitNurtureRequestSerializer,
    NurtureEnrollmentSerializer,
    NurtureSegmentSerializer,
)
from apps.nurturing.models import NurtureSegment
from apps.nurturing.selectors import active_enrollment_for_lead
from apps.nurturing.services import enroll_lead, exit_enrollment, pause_enrollment, resume_enrollment


class NurtureSegmentViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = NurtureSegment.objects.filter(active=True)
    serializer_class = NurtureSegmentSerializer
    permission_classes = [IsAuthenticated]


class EnrollNurtureView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, lead_id):
        lead = get_object_or_404(Lead, id=lead_id)
        serializer = EnrollNurtureRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        enrollment = enroll_lead(lead, serializer.validated_data["segment_code"], context=serializer.validated_data.get("context"))
        return Response(NurtureEnrollmentSerializer(enrollment).data, status=201)


class LeadNurtureView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, lead_id):
        enrollment = active_enrollment_for_lead(lead_id)
        if not enrollment:
            return Response({"detail": "No active nurture enrollment."}, status=404)
        return Response(NurtureEnrollmentSerializer(enrollment).data)


class PauseNurtureView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, lead_id):
        from apps.nurturing.models import NurtureEnrollment

        enrollment = get_object_or_404(NurtureEnrollment, lead_id=lead_id, status="active")
        pause_enrollment(enrollment)
        return Response(NurtureEnrollmentSerializer(enrollment).data)


class ResumeNurtureView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, lead_id):
        from apps.nurturing.models import NurtureEnrollment

        enrollment = get_object_or_404(NurtureEnrollment, lead_id=lead_id, status="paused")
        resume_enrollment(enrollment)
        return Response(NurtureEnrollmentSerializer(enrollment).data)


class ExitNurtureView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, lead_id):
        enrollment = active_enrollment_for_lead(lead_id)
        if not enrollment:
            return Response({"detail": "No active nurture enrollment."}, status=404)
        serializer = ExitNurtureRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        exit_enrollment(enrollment, reason=serializer.validated_data["reason"])
        return Response(NurtureEnrollmentSerializer(enrollment).data)


class ReprofileLeadView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, lead_id):
        lead = get_object_or_404(Lead, id=lead_id)
        TransitionLeadStatusService().execute(lead=lead, target_status=LeadStatus.PROFILING, reason="manual_reprofile_request")
        return Response({"lead_id": str(lead_id), "status": lead.status})
