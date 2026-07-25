from django.contrib import admin

from apps.profiling.models import LeadProfile, LeadProfileField


@admin.register(LeadProfile)
class LeadProfileAdmin(admin.ModelAdmin):
    list_display = ("lead", "affiliation_status", "income_range", "purchase_horizon", "completeness_percentage")
    list_filter = ("affiliation_status", "credit_status", "purchase_horizon")
    search_fields = ("lead__id", "lead__primary_phone")


@admin.register(LeadProfileField)
class LeadProfileFieldAdmin(admin.ModelAdmin):
    list_display = ("lead", "field_name", "value", "source_type", "confidence", "is_verified")
    list_filter = ("field_name", "source_type", "is_verified")

    def has_change_permission(self, request, obj=None):
        return False
