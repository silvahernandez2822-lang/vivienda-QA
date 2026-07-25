from django.contrib import admin

from apps.assignments.models import Assignment


@admin.register(Assignment)
class AssignmentAdmin(admin.ModelAdmin):
    list_display = ("lead", "advisor", "project", "status", "assigned_at", "sla_due_at")
    list_filter = ("status", "advisor")
