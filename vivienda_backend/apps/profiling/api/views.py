from rest_framework import status
from rest_framework.generics import get_object_or_404
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.leads.models import Lead
from apps.profiling.api.serializers import (
    LeadProfileFieldSerializer,
    LeadProfileSerializer,
    ProfileAnswerSerializer,
    VerifyFieldSerializer,
)
from apps.profiling.models import LeadProfileField
from apps.profiling.selectors import missing_critical_fields, missing_questions
from apps.profiling.services import (
    compute_next_question,
    get_or_create_profile,
    recalculate_completeness,
    record_profile_answer,
    verify_profile_field,
)


class LeadProfileView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, lead_id):
        lead = get_object_or_404(Lead, id=lead_id)
        profile = get_or_create_profile(lead)
        return Response(LeadProfileSerializer(profile).data)

    def patch(self, request, lead_id):
        lead = get_object_or_404(Lead, id=lead_id)
        profile = get_or_create_profile(lead)
        serializer = LeadProfileSerializer(profile, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        recalculate_completeness(lead)
        return Response(LeadProfileSerializer(profile).data)


class MissingFieldsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, lead_id):
        lead = get_object_or_404(Lead, id=lead_id)
        profile = getattr(lead, "profile", None)
        return Response(
            {
                "missing_fields": missing_critical_fields(profile),
                "missing_questions": [
                    {"code": q["code"], "text": q["text"], "field_name": q["field_name"]}
                    for q in missing_questions(lead)
                ],
            }
        )


class ProfileAnswersView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, lead_id):
        lead = get_object_or_404(Lead, id=lead_id)
        serializer = ProfileAnswerSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        field_record = record_profile_answer(
            lead,
            question_code=data["question_code"],
            structured_value=data["structured_value"],
            source=data.get("source", "lead_answer"),
            confidence=data.get("confidence", 1.0),
            conversation_id=data.get("conversation_id"),
            message_id=data.get("message_id"),
            correlation_id=getattr(request, "correlation_id", None),
        )
        return Response(LeadProfileFieldSerializer(field_record).data, status=status.HTTP_201_CREATED)


class VerifyFieldView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, lead_id):
        serializer = VerifyFieldSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        field = get_object_or_404(LeadProfileField, id=serializer.validated_data["field_id"], lead_id=lead_id)
        verify_profile_field(field, verified_by=request.user if request.user.is_authenticated else None)
        return Response(LeadProfileFieldSerializer(field).data)


class RecalculateCompletenessView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, lead_id):
        lead = get_object_or_404(Lead, id=lead_id)
        percentage = recalculate_completeness(lead)
        return Response({"lead_id": str(lead_id), "completeness_percentage": percentage})


class NextProfilingQuestionView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, lead_id):
        return Response(compute_next_question(lead_id))
