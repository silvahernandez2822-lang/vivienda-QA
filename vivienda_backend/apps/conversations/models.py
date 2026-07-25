import uuid

from django.db import models

from apps.common.models import TimeStampedModel


class Conversation(TimeStampedModel):
    lead = models.ForeignKey("leads.Lead", related_name="conversations", on_delete=models.CASCADE)
    channel = models.CharField(max_length=32)
    external_thread_id = models.CharField(max_length=255, blank=True)
    status = models.CharField(max_length=20, default="open")
    started_at = models.DateTimeField()
    ended_at = models.DateTimeField(null=True, blank=True)
    bot_handled = models.BooleanField(default=True)
    human_handoff_at = models.DateTimeField(null=True, blank=True)
    context = models.JSONField(default=dict, blank=True)

    class Meta:
        app_label = "conversations"
        ordering = ["-started_at"]

    def __str__(self):
        return f"Conversation({self.channel}, {self.lead_id})"


class Message(TimeStampedModel):
    conversation = models.ForeignKey(Conversation, related_name="messages", on_delete=models.CASCADE)
    direction = models.CharField(max_length=12)  # inbound, outbound
    sender_type = models.CharField(max_length=16)  # lead, bot, advisor, system
    external_message_id = models.CharField(max_length=255, blank=True)
    message_type = models.CharField(max_length=24, default="text")
    content = models.TextField(blank=True)
    structured_content = models.JSONField(default=dict, blank=True)
    status = models.CharField(max_length=20, default="received")
    sent_at = models.DateTimeField()
    raw_payload = models.JSONField(default=dict, blank=True)

    class Meta:
        app_label = "conversations"
        ordering = ["sent_at"]

    def __str__(self):
        return f"{self.direction}:{self.sender_type} @ {self.sent_at}"


class Interaction(TimeStampedModel):
    """Any contact with the lead: message, call, visit, note, override, etc.
    Broader than Message/Conversation which are channel-specific."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    lead = models.ForeignKey("leads.Lead", related_name="interactions", on_delete=models.CASCADE)
    interaction_type = models.CharField(max_length=40)
    channel = models.CharField(max_length=32, blank=True)
    occurred_at = models.DateTimeField(db_index=True)
    actor_type = models.CharField(max_length=24, default="system")
    actor_id = models.UUIDField(null=True, blank=True)
    outcome = models.CharField(max_length=40, blank=True)
    summary = models.TextField(blank=True)
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        app_label = "conversations"
        ordering = ["-occurred_at"]
        indexes = [models.Index(fields=["lead", "occurred_at"])]

    def __str__(self):
        return f"{self.interaction_type} @ {self.occurred_at}"
