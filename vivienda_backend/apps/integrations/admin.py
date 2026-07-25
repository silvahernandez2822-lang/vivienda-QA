from django.contrib import admin

from apps.integrations.models import ExternalSync


@admin.register(ExternalSync)
class ExternalSyncAdmin(admin.ModelAdmin):
    list_display = ("lead", "system", "status", "external_id", "last_synced_at")
    list_filter = ("system", "status")
