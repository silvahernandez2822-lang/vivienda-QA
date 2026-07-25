from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from apps.accounts.models import ApiClient, User


@admin.register(User)
class LeadPlatformUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        ("Plataforma", {"fields": ("role", "phone", "is_active_advisor", "max_concurrent_leads", "zones", "project_focus")}),
    )
    list_display = ("username", "email", "role", "is_active_advisor", "is_staff")
    list_filter = ("role", "is_active_advisor", "is_staff")


@admin.register(ApiClient)
class ApiClientAdmin(admin.ModelAdmin):
    list_display = ("name", "key", "channel", "role", "is_active", "last_used_at")
    readonly_fields = ("id", "created_at", "last_used_at")
