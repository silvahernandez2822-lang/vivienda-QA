from django.contrib import admin

from apps.rules.models import RuleDefinition, RuleExecution


@admin.register(RuleDefinition)
class RuleDefinitionAdmin(admin.ModelAdmin):
    list_display = ("code", "name", "scope", "version", "priority", "active", "effective_from")
    list_filter = ("scope", "active")
    search_fields = ("code", "name")


@admin.register(RuleExecution)
class RuleExecutionAdmin(admin.ModelAdmin):
    list_display = ("rule", "lead", "matched", "rule_version", "execution_time_ms", "created_at")
    list_filter = ("matched", "rule")

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False
