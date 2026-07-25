"""Root URL configuration.

Every domain endpoint lives under `/api/v1/`, per spec section 10.1. Each
app owns its own `api/urls.py`; this file just concatenates them so the
mapping in the spec stays traceable to a single app per prefix.
"""
from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularRedocView, SpectacularSwaggerView
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

api_v1_patterns = []

for module in [
    "apps.leads.api.urls",
    "apps.profiling.api.urls",
    "apps.conversations.api.urls",
    "apps.projects.api.urls",
    "apps.rules.api.urls",
    "apps.scoring.api.urls",
    "apps.recommendations.api.urls",
    "apps.decisions.api.urls",
    "apps.nurturing.api.urls",
    "apps.assignments.api.urls",
    "apps.appointments.api.urls",
    "apps.events.api.urls",
    "apps.integrations.api.urls",
    "apps.analytics.api.urls",
    "apps.storefront.api.urls",
]:
    api_v1_patterns.append(path("", include(module)))

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/v1/", include(api_v1_patterns)),
    path("api/v1/auth/token/", TokenObtainPairView.as_view(), name="token-obtain-pair"),
    path("api/v1/auth/token/refresh/", TokenRefreshView.as_view(), name="token-refresh"),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
    path("api/redoc/", SpectacularRedocView.as_view(url_name="schema"), name="redoc"),
]
