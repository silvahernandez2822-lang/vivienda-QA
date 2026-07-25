from django.contrib import admin

from apps.projects.models import Project, ProjectBuyerProfile, ProjectEligibilityRule, ProjectStage


class ProjectStageInline(admin.TabularInline):
    model = ProjectStage
    extra = 0


class ProjectEligibilityRuleInline(admin.TabularInline):
    model = ProjectEligibilityRule
    extra = 0


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ("code", "name", "city", "status", "min_price", "max_price", "available_units")
    list_filter = ("status", "city", "allows_non_affiliates")
    search_fields = ("code", "name", "city")
    inlines = [ProjectStageInline, ProjectEligibilityRuleInline]


@admin.register(ProjectBuyerProfile)
class ProjectBuyerProfileAdmin(admin.ModelAdmin):
    list_display = ("project", "snapshot_date", "sample_size", "source")
