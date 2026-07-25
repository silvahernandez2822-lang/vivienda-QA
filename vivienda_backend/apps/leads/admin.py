from django.contrib import admin

from apps.leads.models import Consent, Lead, LeadIdentity, LeadSource


class LeadIdentityInline(admin.TabularInline):
    model = LeadIdentity
    extra = 0


class LeadSourceInline(admin.TabularInline):
    model = LeadSource
    extra = 0


class ConsentInline(admin.TabularInline):
    model = Consent
    extra = 0


@admin.register(Lead)
class LeadAdmin(admin.ModelAdmin):
    list_display = ("id", "preferred_name", "primary_phone", "primary_email", "status", "current_score", "owner")
    list_filter = ("status", "temperature")
    search_fields = ("preferred_name", "primary_phone", "primary_email", "id")
    inlines = [LeadIdentityInline, LeadSourceInline, ConsentInline]
    readonly_fields = ("id", "created_at", "updated_at", "current_score", "current_score_grade", "current_decision")
