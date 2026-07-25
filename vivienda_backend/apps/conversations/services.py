from django.db import transaction
from django.utils import timezone

from apps.conversations.models import Conversation, Interaction, Message
from apps.events.enums import EventType
from apps.events.services import emit_lead_event


@transaction.atomic
def start_conversation(lead, *, channel, external_thread_id="", context=None):
    conversation = Conversation.objects.create(
        lead=lead,
        channel=channel,
        external_thread_id=external_thread_id,
        started_at=timezone.now(),
        context=context or {},
    )
    return conversation


@transaction.atomic
def record_message(conversation: Conversation, *, direction, sender_type, content="", message_type="text", structured_content=None, raw_payload=None, external_message_id=""):
    message = Message.objects.create(
        conversation=conversation,
        direction=direction,
        sender_type=sender_type,
        message_type=message_type,
        content=content,
        structured_content=structured_content or {},
        raw_payload=raw_payload or {},
        external_message_id=external_message_id,
        sent_at=timezone.now(),
    )
    lead = conversation.lead
    lead.last_interaction_at = timezone.now()
    lead.save(update_fields=["last_interaction_at", "updated_at"])

    Interaction.objects.create(
        lead=lead,
        interaction_type="message",
        channel=conversation.channel,
        occurred_at=message.sent_at,
        actor_type=sender_type,
        outcome="received" if direction == "inbound" else "sent",
        summary=content[:280],
    )
    emit_lead_event(
        lead=lead,
        event_type=EventType.LEAD_INTERACTION_RECORDED,
        payload={"conversation_id": str(conversation.id), "direction": direction, "sender_type": sender_type},
    )
    return message


def handoff_to_human(conversation: Conversation):
    conversation.bot_handled = False
    conversation.human_handoff_at = timezone.now()
    conversation.save(update_fields=["bot_handled", "human_handoff_at", "updated_at"])
    return conversation


def close_conversation(conversation: Conversation):
    conversation.status = "closed"
    conversation.ended_at = timezone.now()
    conversation.save(update_fields=["status", "ended_at", "updated_at"])
    return conversation
