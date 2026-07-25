from rest_framework import serializers

from apps.projects.models import Project, ProjectEligibilityRule, ProjectStage


class ProjectStageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProjectStage
        fields = ["id", "code", "name", "status", "delivery_date", "min_price", "max_price", "available_units"]


class ProjectEligibilityRuleSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProjectEligibilityRule
        fields = [
            "id",
            "project",
            "rule_type",
            "operator",
            "expected_value",
            "weight",
            "is_hard_constraint",
            "active",
            "reason_template",
        ]
        read_only_fields = ["project"]


class ProjectSerializer(serializers.ModelSerializer):
    stages = ProjectStageSerializer(many=True, read_only=True)
    eligibility_rules = ProjectEligibilityRuleSerializer(many=True, read_only=True)

    class Meta:
        model = Project
        fields = [
            "id",
            "code",
            "name",
            "slug",
            "status",
            "city",
            "department",
            "locality_or_municipality",
            "latitude",
            "longitude",
            "min_price",
            "max_price",
            "min_income",
            "max_income",
            "allows_non_affiliates",
            "affiliate_priority",
            "available_units",
            "brochure_url",
            "virtual_tour_url",
            "description",
            "amenities",
            "metadata",
            "stages",
            "eligibility_rules",
            "created_at",
            "updated_at",
        ]


class ProjectListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Project
        fields = [
            "id",
            "code",
            "name",
            "status",
            "city",
            "min_price",
            "max_price",
            "available_units",
            "brochure_url",
        ]
