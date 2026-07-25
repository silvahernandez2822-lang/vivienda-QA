from django.contrib import admin

from apps.conversations.models import Conversation, Interaction, Message


class MessageInline(admin.TabularInline):
    model = Message
    extra = 0


@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    list_display = ("id", "lead", "channel", "status", "bot_handled", "started_at")
    list_filter = ("channel", "status", "bot_handled")
    inlines = [MessageInline]


@admin.register(Interaction)
class InteractionAdmin(admin.ModelAdmin):
    list_display = ("lead", "interaction_type", "channel", "occurred_at", "outcome")
    list_filter = ("interaction_type", "channel")
