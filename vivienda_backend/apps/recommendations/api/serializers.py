from rest_framework import serializers

from apps.recommendations.models import ProjectRecommendation, RecommendationRun


class ProjectRecommendationSerializer(serializers.ModelSerializer):
    project_name = serializers.CharField(source="project.name", read_only=True)
    project_code = serializers.CharField(source="project.code", read_only=True)

    class Meta:
        model = ProjectRecommendation
        fields = [
            "id",
            "project",
            "project_code",
            "project_name",
            "rank",
            "compatibility_score",
            "eligible",
            "reasons",
            "blockers",
            "estimated_financing",
            "expires_at",
        ]


class RecommendationRunSerializer(serializers.ModelSerializer):
    recommendations = ProjectRecommendationSerializer(many=True, read_only=True)

    class Meta:
        model = RecommendationRun
        fields = ["id", "lead", "engine_version", "status", "generated_at", "recommendations"]
