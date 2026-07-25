from django.contrib import admin

from apps.decisions.models import Decision, DecisionOverride


@admin.register(Decision)
class DecisionAdmin(admin.ModelAdmin):
    list_display = ("lead", "decision_type", "status", "next_action", "score_snapshot", "created_at")
    list_filter = ("decision_type", "status")

    def has_change_permission(self, request, obj=None):
        return False


@admin.register(DecisionOverride)
class DecisionOverrideAdmin(admin.ModelAdmin):
    list_display = ("decision", "user", "created_at")
