"""Project recommender (spec section 7.11).

Strategy: filter active projects -> apply hard constraints -> weighted
compatibility score -> penalize incomplete profile data -> sort -> top 3 ->
explain matches and blockers. Buyer-persona distributions (ProjectBuyerProfile)
are used only to *enrich explanations*, never as hard exclusion criteria
(spec section 24).
"""
from dataclasses import dataclass, field
from decimal import Decimal

from django.utils import timezone

from apps.projects.enums import RuleOperator
from apps.projects.models import Project, ProjectEligibilityRule
from apps.projects.selectors import active_projects
from apps.recommendations.models import ProjectRecommendation, RecommendationRun

MAX_RECOMMENDATIONS = 3

OPERATORS = {
    RuleOperator.EQ: lambda a, e: a == e,
    RuleOperator.NEQ: lambda a, e: a != e,
    RuleOperator.GTE: lambda a, e: a is not None and a >= e,
    RuleOperator.LTE: lambda a, e: a is not None and a <= e,
    RuleOperator.GT: lambda a, e: a is not None and a > e,
    RuleOperator.LT: lambda a, e: a is not None and a < e,
    RuleOperator.IN: lambda a, e: a in e,
    RuleOperator.CONTAINS: lambda a, e: e in (a or []),
    RuleOperator.EXISTS: lambda a, e: (a is not None) == bool(e),
}

PROFILE_FIELD_MAP = {
    "min_income": "monthly_household_income",
    "max_budget": "max_budget",
    "min_budget": "max_budget",
    "location": "city",
    "affiliation": "affiliation_status",
    "purchase_horizon": "purchase_horizon",
    "down_payment_capacity": "has_down_payment",
    "subsidy": "subsidy_interest",
    "household_type": "family_segment",
}


@dataclass
class RecommendationResult:
    project: Project
    compatibility_score: float
    eligible: bool
    reasons: list = field(default_factory=list)
    blockers: list = field(default_factory=list)
    estimated_financing: dict = field(default_factory=dict)


def _evaluate_rule(rule: ProjectEligibilityRule, profile):
    field_name = PROFILE_FIELD_MAP.get(rule.rule_type)
    actual_value = getattr(profile, field_name, None) if (profile and field_name) else None
    comparator = OPERATORS.get(rule.operator)
    if comparator is None:
        return True
    try:
        return bool(comparator(actual_value, rule.expected_value))
    except TypeError:
        return False


class ProjectRecommender:
    engine_version = "recommender_v1"

    def generate(self, *, lead, snapshot: dict, rule_result=None, score=None, persist=True) -> RecommendationRun | list[RecommendationResult]:
        profile = getattr(lead, "profile", None)
        candidates = active_projects().prefetch_related("eligibility_rules", "buyer_profiles")

        results: list[RecommendationResult] = []
        for project in candidates:
            results.append(self._score_project(project, profile))

        results.sort(key=lambda r: r.compatibility_score, reverse=True)
        top_results = [r for r in results if r.eligible][:MAX_RECOMMENDATIONS]
        if not top_results:
            # still surface the closest options, marked ineligible, so the
            # advisor/dossier understands why nothing qualified.
            top_results = results[:MAX_RECOMMENDATIONS]

        if not persist:
            return top_results

        run = RecommendationRun.objects.create(
            lead=lead, engine_version=self.engine_version, input_snapshot=snapshot, generated_at=timezone.now()
        )
        for rank, result in enumerate(top_results, start=1):
            ProjectRecommendation.objects.create(
                run=run,
                project=result.project,
                rank=rank,
                compatibility_score=Decimal(str(result.compatibility_score)),
                eligible=result.eligible,
                reasons=result.reasons,
                blockers=result.blockers,
                estimated_financing=result.estimated_financing,
            )
        return run

    def _score_project(self, project: Project, profile) -> RecommendationResult:
        reasons, blockers = [], []
        weighted_score = 50.0  # neutral baseline
        eligible = True

        if profile and profile.city and project.city and profile.city.strip().lower() == project.city.strip().lower():
            weighted_score += 15
            reasons.append("La ubicación coincide con la ciudad deseada.")

        if profile and profile.monthly_household_income:
            income = profile.monthly_household_income
            if (project.min_income is None or income >= project.min_income) and (
                project.max_income is None or income <= project.max_income
            ):
                weighted_score += 15
                reasons.append("El rango de ingresos es compatible.")
            else:
                weighted_score -= 15
                blockers.append("El ingreso declarado no coincide con el rango del proyecto.")

        if profile and profile.max_budget and project.min_price:
            if profile.max_budget >= project.min_price:
                weighted_score += 10
                reasons.append("El presupuesto estimado es suficiente.")
            else:
                weighted_score -= 20
                blockers.append("El presupuesto es inferior al precio mínimo del proyecto.")
                eligible = False

        if profile and profile.affiliation_status == "affiliate" and project.affiliate_priority:
            weighted_score += 10
            reasons.append("El lead es afiliado y el proyecto prioriza afiliados.")
        elif profile and profile.affiliation_status == "non_affiliate" and not project.allows_non_affiliates:
            blockers.append("El proyecto no admite compradores no afiliados.")
            eligible = False

        if project.available_units == 0:
            blockers.append("El proyecto no tiene unidades disponibles.")
            eligible = False

        # Hard/soft eligibility rules configured per project.
        for rule in project.eligibility_rules.filter(active=True):
            matched = _evaluate_rule(rule, profile)
            if matched:
                weighted_score += float(rule.weight)
                if rule.reason_template:
                    reasons.append(rule.reason_template)
            elif rule.is_hard_constraint:
                eligible = False
                blockers.append(rule.reason_template or f"No cumple la restricción: {rule.rule_type}")

        # Incomplete-information penalty.
        completeness = getattr(profile, "completeness_percentage", 0) if profile else 0
        if not completeness or completeness < 60:
            weighted_score -= 10
            blockers.append("Información de perfil incompleta; la compatibilidad puede variar.")

        weighted_score = max(0.0, min(100.0, weighted_score))

        estimated_financing = {}
        if profile and profile.max_budget and project.min_price:
            estimated_financing = {
                "estimated_down_payment": float(profile.down_payment_amount or 0),
                "estimated_balance": float(max(project.min_price - (profile.down_payment_amount or 0), 0)),
            }

        return RecommendationResult(
            project=project,
            compatibility_score=round(weighted_score, 2),
            eligible=eligible,
            reasons=reasons,
            blockers=blockers,
            estimated_financing=estimated_financing,
        )


recommender = ProjectRecommender()
