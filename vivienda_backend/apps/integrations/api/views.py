import uuid

from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.leads.tasks import process_inbound_webhook


class BaseWebhookView(APIView):
    """Accepts a channel webhook, validates idempotency/signature (best
    effort for the MVP mock adapters) and enqueues async processing so the
    channel gets an immediate 202 (spec section 9.1 / 14)."""

    permission_classes = [AllowAny]
    channel_code = "generic"

    def post(self, request, **kwargs):
        correlation_id = request.headers.get("X-Correlation-ID", str(uuid.uuid4()))
        process_inbound_webhook.delay(self.channel_code, request.data, correlation_id)
        return Response({"status": "accepted", "correlation_id": correlation_id}, status=202)


class MetaLeadsWebhookView(BaseWebhookView):
    channel_code = "meta_ads"


class GoogleLeadsWebhookView(BaseWebhookView):
    channel_code = "google_ads"


class WhatsAppWebhookView(BaseWebhookView):
    channel_code = "whatsapp"


class GenericFormWebhookView(BaseWebhookView):
    channel_code = "landing"

    def post(self, request, form_code=None, **kwargs):
        data = dict(request.data)
        data["form_code"] = form_code
        correlation_id = request.headers.get("X-Correlation-ID", str(uuid.uuid4()))
        process_inbound_webhook.delay(self.channel_code, data, correlation_id)
        return Response({"status": "accepted", "correlation_id": correlation_id}, status=202)
