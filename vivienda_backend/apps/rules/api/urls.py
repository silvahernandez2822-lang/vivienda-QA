from django.urls import path
from rest_framework.routers import DefaultRouter

from apps.rules.api.views import EvaluateRulesView, LeadRuleExecutionListView, RuleDefinitionViewSet

router = DefaultRouter()
router.register("rules", RuleDefinitionViewSet, basename="rule")

urlpatterns = router.urls + [
    path("rules/evaluate/", EvaluateRulesView.as_view(), name="rules-evaluate"),
    path(
        "leads/<uuid:lead_id>/rule-executions/",
        LeadRuleExecutionListView.as_view({"get": "list"}),
        name="lead-rule-executions",
    ),
]
