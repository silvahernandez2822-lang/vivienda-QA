from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.generics import get_object_or_404
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.conversations.models import Conversation, Interaction
from apps.conversations.services import close_conversation, handoff_to_human, record_message, start_conversation
from apps.conversations.api.serializers import ConversationSerializer, InteractionSerializer, MessageSerializer
from apps.leads.models import Lead


class ConversationViewSet(viewsets.ModelViewSet):
    queryset = Conversation.objects.all().prefetch_related("messages")
    serializer_class = ConversationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        qs = super().get_queryset()
        lead_id = self.kwargs.get("lead_id")
        if lead_id:
            qs = qs.filter(lead_id=lead_id)
        return qs

    def create(self, request, *args, **kwargs):
        lead = get_object_or_404(Lead, id=request.data.get("lead"))
        conversation = start_conversation(
            lead,
            channel=request.data.get("channel"),
            external_thread_id=request.data.get("external_thread_id", ""),
            context=request.data.get("context", {}),
        )
        return Response(ConversationSerializer(conversation).data, status=201)

    @action(detail=True, methods=["post"], url_path="messages")
    def messages(self, request, pk=None):
        conversation = self.get_object()
        message = record_message(
            conversation,
            direction=request.data.get("direction", "inbound"),
            sender_type=request.data.get("sender_type", "lead"),
            content=request.data.get("content", ""),
            message_type=request.data.get("message_type", "text"),
            structured_content=request.data.get("structured_content", {}),
            raw_payload=request.data.get("raw_payload", {}),
            external_message_id=request.data.get("external_message_id", ""),
        )
        return Response(MessageSerializer(message).data, status=201)

    @action(detail=True, methods=["post"], url_path="handoff")
    def handoff(self, request, pk=None):
        conversation = handoff_to_human(self.get_object())
        return Response(ConversationSerializer(conversation).data)

    @action(detail=True, methods=["post"], url_path="close")
    def close(self, request, pk=None):
        conversation = close_conversation(self.get_object())
        return Response(ConversationSerializer(conversation).data)


class LeadInteractionListView(viewsets.ReadOnlyModelViewSet):
    serializer_class = InteractionSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Interaction.objects.filter(lead_id=self.kwargs["lead_id"])
