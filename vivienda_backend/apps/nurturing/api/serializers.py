from rest_framework import serializers

from apps.nurturing.models import NurtureEnrollment, NurtureSegment, NurtureStep


class NurtureSegmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = NurtureSegment
        fields = ["id", "code", "name", "description", "entry_conditions", "exit_conditions", "active"]


class NurtureStepSerializer(serializers.ModelSerializer):
    class Meta:
        model = NurtureStep
        fields = ["id", "sequence", "action_type", "channel", "template_code", "scheduled_at", "executed_at", "status", "result"]


class NurtureEnrollmentSerializer(serializers.ModelSerializer):
    steps = NurtureStepSerializer(many=True, read_only=True)
    segment_code = serializers.CharField(source="segment.code", read_only=True)

    class Meta:
        model = NurtureEnrollment
        fields = [
            "id",
            "lead",
            "segment",
            "segment_code",
            "status",
            "enrolled_at",
            "next_step_at",
            "exited_at",
            "exit_reason",
            "context",
            "steps",
        ]


class EnrollNurtureRequestSerializer(serializers.Serializer):
    segment_code = serializers.CharField()
    context = serializers.JSONField(required=False, default=dict)


class ExitNurtureRequestSerializer(serializers.Serializer):
    reason = serializers.CharField()
