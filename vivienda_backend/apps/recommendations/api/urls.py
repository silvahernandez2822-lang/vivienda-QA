from django.urls import path

from apps.recommendations.api.views import (
    GenerateRecommendationsView,
    LatestRecommendationsView,
    RejectRecommendationView,
    SelectRecommendationView,
)

urlpatterns = [
    path(
        "leads/<uuid:lead_id>/recommendations/generate/",
        GenerateRecommendationsView.as_view(),
        name="lead-recommendations-generate",
    ),
    path(
        "leads/<uuid:lead_id>/recommendations/latest/",
        LatestRecommendationsView.as_view(),
        name="lead-recommendations-latest",
    ),
    path(
        "leads/<uuid:lead_id>/recommendations/<uuid:recommendation_id>/select/",
        SelectRecommendationView.as_view(),
        name="lead-recommendation-select",
    ),
    path(
        "leads/<uuid:lead_id>/recommendations/<uuid:recommendation_id>/reject/",
        RejectRecommendationView.as_view(),
        name="lead-recommendation-reject",
    ),
]
