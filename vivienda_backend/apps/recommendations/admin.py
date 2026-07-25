from django.contrib import admin

from apps.recommendations.models import ProjectRecommendation, RecommendationRun


class ProjectRecommendationInline(admin.TabularInline):
    model = ProjectRecommendation
    extra = 0


@admin.register(RecommendationRun)
class RecommendationRunAdmin(admin.ModelAdmin):
    list_display = ("lead", "engine_version", "status", "generated_at")
    inlines = [ProjectRecommendationInline]

    def has_change_permission(self, request, obj=None):
        return False
