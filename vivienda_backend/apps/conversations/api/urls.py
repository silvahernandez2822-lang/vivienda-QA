from django.urls import path
from rest_framework.routers import DefaultRouter

from apps.conversations.api.views import ConversationViewSet, LeadInteractionListView

router = DefaultRouter()
router.register("conversations", ConversationViewSet, basename="conversation")

urlpatterns = router.urls + [
    path(
        "leads/<uuid:lead_id>/conversations/",
        ConversationViewSet.as_view({"get": "list"}),
        name="lead-conversations",
    ),
    path(
        "leads/<uuid:lead_id>/interactions/",
        LeadInteractionListView.as_view({"get": "list"}),
        name="lead-interactions",
    ),
]
