from django.urls import path
from rest_framework.routers import DefaultRouter

from apps.scoring.api.views import (
    CalculateScoreView,
    LatestLeadScoreView,
    LeadScoreListView,
    ScoreModelViewSet,
)

router = DefaultRouter()
router.register("score-models", ScoreModelViewSet, basename="score-model")

urlpatterns = router.urls + [
    path("leads/<uuid:lead_id>/scores/calculate/", CalculateScoreView.as_view(), name="lead-score-calculate"),
    path("leads/<uuid:lead_id>/scores/", LeadScoreListView.as_view({"get": "list"}), name="lead-scores"),
    path("leads/<uuid:lead_id>/scores/latest/", LatestLeadScoreView.as_view(), name="lead-score-latest"),
]
