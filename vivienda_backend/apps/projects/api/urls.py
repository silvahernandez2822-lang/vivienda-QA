from django.urls import path
from rest_framework.routers import DefaultRouter

from apps.projects.api.views import ProjectEligibilityRuleViewSet, ProjectViewSet

router = DefaultRouter()
router.register("projects", ProjectViewSet, basename="project")

urlpatterns = router.urls + [
    path(
        "projects/<uuid:project_id>/eligibility-rules/",
        ProjectEligibilityRuleViewSet.as_view({"get": "list", "post": "create"}),
        name="project-eligibility-rules",
    ),
    path(
        "projects/<uuid:project_id>/eligibility-rules/<uuid:pk>/",
        ProjectEligibilityRuleViewSet.as_view({"get": "retrieve", "put": "update", "delete": "destroy"}),
        name="project-eligibility-rule-detail",
    ),
]
