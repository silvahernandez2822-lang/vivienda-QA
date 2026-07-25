from django.contrib import admin

from apps.events.models import LeadEvent


@admin.register(LeadEvent)
class LeadEventAdmin(admin.ModelAdmin):
    list_display = ("event_type", "lead", "occurred_at", "actor_type", "correlation_id")
    list_filter = ("event_type", "actor_type")
    search_fields = ("lead__id", "correlation_id")
    date_hierarchy = "occurred_at"

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
