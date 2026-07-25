from django.contrib import admin

from apps.scoring.models import LeadScore, ScoreFactor, ScoreModel


@admin.register(ScoreModel)
class ScoreModelAdmin(admin.ModelAdmin):
    list_display = ("code", "version", "name", "active", "trained_at")
    list_filter = ("active",)


class ScoreFactorInline(admin.TabularInline):
    model = ScoreFactor
    extra = 0


@admin.register(LeadScore)
class LeadScoreAdmin(admin.ModelAdmin):
    list_display = ("lead", "model", "score", "grade", "calculated_at", "trigger")
    list_filter = ("grade", "model")
    inlines = [ScoreFactorInline]

    def has_change_permission(self, request, obj=None):
        return False
