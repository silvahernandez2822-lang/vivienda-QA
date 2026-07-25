from rest_framework import serializers

from apps.conversations.models import Conversation, Interaction, Message


class MessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = Message
        fields = [
            "id",
            "conversation",
            "direction",
            "sender_type",
            "external_message_id",
            "message_type",
            "content",
            "structured_content",
            "status",
            "sent_at",
        ]
        read_only_fields = ["conversation", "sent_at"]


class ConversationSerializer(serializers.ModelSerializer):
    messages = MessageSerializer(many=True, read_only=True)

    class Meta:
        model = Conversation
        fields = [
            "id",
            "lead",
            "channel",
            "external_thread_id",
            "status",
            "started_at",
            "ended_at",
            "bot_handled",
            "human_handoff_at",
            "context",
            "messages",
        ]
        read_only_fields = ["started_at", "ended_at", "bot_handled", "human_handoff_at"]


class InteractionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Interaction
        fields = [
            "id",
            "lead",
            "interaction_type",
            "channel",
            "occurred_at",
            "actor_type",
            "actor_id",
            "outcome",
            "summary",
            "metadata",
        ]
