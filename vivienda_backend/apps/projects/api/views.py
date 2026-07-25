from django_filters import rest_framework as filters
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from apps.common.permissions import IsBusinessAdmin
from apps.projects.models import Project, ProjectEligibilityRule
from apps.projects.api.serializers import (
    ProjectEligibilityRuleSerializer,
    ProjectListSerializer,
    ProjectSerializer,
)


class ProjectFilter(filters.FilterSet):
    class Meta:
        model = Project
        fields = {
            "status": ["exact"],
            "city": ["exact", "icontains"],
            "allows_non_affiliates": ["exact"],
        }


class ProjectViewSet(viewsets.ModelViewSet):
    queryset = Project.objects.all().prefetch_related("stages", "eligibility_rules")
    filterset_class = ProjectFilter
    search_fields = ["code", "name", "city"]
    ordering_fields = ["name", "min_price", "max_price", "created_at"]

    def get_serializer_class(self):
        if self.action == "list":
            return ProjectListSerializer
        return ProjectSerializer

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy"):
            return [IsBusinessAdmin()]
        return [IsAuthenticated()]


class ProjectEligibilityRuleViewSet(viewsets.ModelViewSet):
    serializer_class = ProjectEligibilityRuleSerializer
    permission_classes = [IsBusinessAdmin]

    def get_queryset(self):
        return ProjectEligibilityRule.objects.filter(project_id=self.kwargs["project_id"])

    def perform_create(self, serializer):
        serializer.save(project_id=self.kwargs["project_id"])
