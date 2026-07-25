from django.contrib import admin

from apps.nurturing.models import NurtureEnrollment, NurtureSegment, NurtureStep


class NurtureStepInline(admin.TabularInline):
    model = NurtureStep
    extra = 0


@admin.register(NurtureSegment)
class NurtureSegmentAdmin(admin.ModelAdmin):
    list_display = ("code", "name", "active")


@admin.register(NurtureEnrollment)
class NurtureEnrollmentAdmin(admin.ModelAdmin):
    list_display = ("lead", "segment", "status", "enrolled_at", "next_step_at")
    list_filter = ("status", "segment")
    inlines = [NurtureStepInline]
