from django.urls import path

from apps.decisions.api.views import (
    CurrentDecisionView,
    EvaluateDecisionView,
    ExecuteDecisionView,
    LeadDecisionListView,
    OverrideDecisionView,
)

urlpatterns = [
    path("leads/<uuid:lead_id>/decisions/evaluate/", EvaluateDecisionView.as_view(), name="lead-decisions-evaluate"),
    path("leads/<uuid:lead_id>/decisions/", LeadDecisionListView.as_view(), name="lead-decisions"),
    path("leads/<uuid:lead_id>/decisions/current/", CurrentDecisionView.as_view(), name="lead-decisions-current"),
    path(
        "leads/<uuid:lead_id>/decisions/<uuid:decision_id>/execute/",
        ExecuteDecisionView.as_view(),
        name="lead-decision-execute",
    ),
    path(
        "leads/<uuid:lead_id>/decisions/<uuid:decision_id>/override/",
        OverrideDecisionView.as_view(),
        name="lead-decision-override",
    ),
]
