from django.urls import path

from apps.integrations.api.views import (
    GenericFormWebhookView,
    GoogleLeadsWebhookView,
    MetaLeadsWebhookView,
    WhatsAppWebhookView,
)

urlpatterns = [
    path("webhooks/meta/leads/", MetaLeadsWebhookView.as_view(), name="webhook-meta-leads"),
    path("webhooks/google/leads/", GoogleLeadsWebhookView.as_view(), name="webhook-google-leads"),
    path("webhooks/whatsapp/messages/", WhatsAppWebhookView.as_view(), name="webhook-whatsapp-messages"),
    path("webhooks/forms/<str:form_code>/", GenericFormWebhookView.as_view(), name="webhook-generic-form"),
]
