from django.contrib import admin

from apps.ai.models import AIInvocation


@admin.register(AIInvocation)
class AIInvocationAdmin(admin.ModelAdmin):
    list_display = ("use_case", "provider", "model", "status", "confidence", "created_at")
    list_filter = ("use_case", "provider", "status")

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False
