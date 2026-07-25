from django.urls import path

from apps.storefront.api.views import (
    ChatMessageView,
    ChatStartView,
    PublicProjectDetailView,
    PublicProjectListView,
)

urlpatterns = [
    path("public/projects/", PublicProjectListView.as_view(), name="public-project-list"),
    path("public/projects/<slug:slug>/", PublicProjectDetailView.as_view(), name="public-project-detail"),
    path("public/chat/start/", ChatStartView.as_view(), name="public-chat-start"),
    path("public/chat/message/", ChatMessageView.as_view(), name="public-chat-message"),
]
