from rest_framework import serializers

from apps.accounts.models import User
from apps.assignments.models import Assignment


class AdvisorSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "first_name", "last_name", "email", "phone", "is_active_advisor", "zones", "project_focus", "max_concurrent_leads"]


class AssignmentSerializer(serializers.ModelSerializer):
    advisor_name = serializers.CharField(source="advisor.get_full_name", read_only=True)

    class Meta:
        model = Assignment
        fields = [
            "id",
            "lead",
            "advisor",
            "advisor_name",
            "project",
            "status",
            "assigned_at",
            "accepted_at",
            "completed_at",
            "assignment_reason",
            "priority",
            "sla_due_at",
        ]
        read_only_fields = ["advisor", "assigned_at", "assignment_reason"]
