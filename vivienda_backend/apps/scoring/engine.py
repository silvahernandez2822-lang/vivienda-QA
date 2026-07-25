"""Rules-based, explainable lead scoring (spec section 7.10).

Weights come from the active `ScoreModel.configuration` so they can be
recalibrated without a deployment, per spec's explicit warning that the
initial weights are not final.
"""
from dataclasses import dataclass, field
from decimal import Decimal

from django.utils import timezone

from apps.scoring.models import LeadScore, ScoreFactor, ScoreModel

DEFAULT_WEIGHTS = {
    "affiliate_verified": 20,
    "income_compatible": 20,
    "down_payment_or_savings": 12,
    "credit_preapproved": 15,
    "purchase_within_3_months": 12,
    "compatible_project_identified": 10,
    "high_intent_declared": 8,
    "minimum_data_complete": 3,
    "credit_issues_declared": -20,
    "no_capacity_for_active_projects": -25,
    "non_affiliate_quota_restricted": -20,
    "exploring_only": -10,
}

DEFAULT_THRESHOLDS = {"sales_ready": 80, "priority_profiling": 60, "nurture_active": 30}


def grade_for_score(score: float, thresholds: dict) -> str:
    if score >= thresholds.get("sales_ready", 80):
        return "A"
    if score >= thresholds.get("priority_profiling", 60):
        return "B"
    if score >= thresholds.get("nurture_active", 30):
        return "C"
    return "D"


@dataclass
class ScoreFactorResult:
    code: str
    label: str
    contribution: float
    explanation: str
    raw_value: object = None

    @property
    def direction(self):
        return "positive" if self.contribution >= 0 else "negative"


@dataclass
class ScoreResult:
    score: float
    grade: str
    factors: list = field(default_factory=list)
    probability: float | None = None


def _get_active_score_model() -> ScoreModel:
    model = ScoreModel.objects.filter(active=True).order_by("-version").first()
    if model:
        return model
    return ScoreModel(
        code="rules_v1", version=1, name="Rules-based scoring v1", configuration={"weights": DEFAULT_WEIGHTS, "thresholds": DEFAULT_THRESHOLDS}
    )


def _has_compatible_active_project(profile) -> bool:
    from apps.projects.selectors import active_projects

    if not profile or not profile.monthly_household_income:
        return False
    income = profile.monthly_household_income
    budget = profile.max_budget
    qs = active_projects()
    if income:
        qs = qs.filter(models_q_income(income))
    return qs.exists()


def models_q_income(income):
    from django.db.models import Q

    return (Q(min_income__isnull=True) | Q(min_income__lte=income)) & (Q(max_income__isnull=True) | Q(max_income__gte=income))


class ScoreEngine:
    def calculate(self, lead, snapshot: dict, rule_result, trigger: str, persist: bool = True) -> "LeadScore":
        score_model = _get_active_score_model()
        weights = score_model.configuration.get("weights", DEFAULT_WEIGHTS)
        thresholds = score_model.configuration.get("thresholds", DEFAULT_THRESHOLDS)

        profile = getattr(lead, "profile", None)
        factors: list[ScoreFactorResult] = []

        if profile and profile.affiliation_status == "affiliate" and profile.affiliation_verified:
            factors.append(
                ScoreFactorResult(
                    "affiliate_verified",
                    "Afiliado verificado",
                    weights.get("affiliate_verified", 0),
                    "La afiliación fue confirmada por el lead.",
                )
            )

        income_compatible = _has_compatible_active_project(profile)
        if income_compatible:
            factors.append(
                ScoreFactorResult(
                    "income_compatible",
                    "Ingresos compatibles",
                    weights.get("income_compatible", 0),
                    "El ingreso coincide con al menos un proyecto activo.",
                )
            )
        else:
            factors.append(
                ScoreFactorResult(
                    "no_capacity_for_active_projects",
                    "Sin capacidad estimada para proyectos activos",
                    weights.get("no_capacity_for_active_projects", 0),
                    "No hay proyectos activos compatibles con el ingreso declarado.",
                )
            )

        if profile and (profile.has_down_payment or profile.has_savings):
            factors.append(
                ScoreFactorResult(
                    "down_payment_or_savings",
                    "Cuota inicial o ahorro suficiente",
                    weights.get("down_payment_or_savings", 0),
                    "El lead cuenta con cuota inicial o ahorro programado.",
                )
            )

        if profile and profile.has_preapproval:
            factors.append(
                ScoreFactorResult(
                    "credit_preapproved",
                    "Preaprobación de crédito",
                    weights.get("credit_preapproved", 0),
                    "El lead ya cuenta con preaprobación de crédito.",
                )
            )

        if profile and profile.purchase_horizon == "0_3_months":
            factors.append(
                ScoreFactorResult(
                    "purchase_within_3_months",
                    "Compra en menos de tres meses",
                    weights.get("purchase_within_3_months", 0),
                    "El lead planea comprar en los próximos tres meses.",
                )
            )

        if rule_result and any("project" in code for code in rule_result.reason_codes):
            pass  # placeholder hook for future rule-driven project signals

        if getattr(lead, "recommendation_runs", None) and lead.recommendation_runs.filter(recommendations__eligible=True).exists():
            factors.append(
                ScoreFactorResult(
                    "compatible_project_identified",
                    "Proyecto compatible identificado",
                    weights.get("compatible_project_identified", 0),
                    "El recomendador identificó al menos un proyecto elegible.",
                )
            )

        if profile and profile.purchase_horizon in ("0_3_months", "3_6_months") and profile.purchase_intent == "high":
            factors.append(
                ScoreFactorResult(
                    "high_intent_declared",
                    "Alta intención declarada",
                    weights.get("high_intent_declared", 0),
                    "El lead declaró alta intención de compra.",
                )
            )

        completeness = getattr(profile, "completeness_percentage", 0) if profile else 0
        if completeness and completeness >= 100:
            factors.append(
                ScoreFactorResult(
                    "minimum_data_complete",
                    "Datos mínimos completos",
                    weights.get("minimum_data_complete", 0),
                    "El perfil cuenta con todos los datos mínimos requeridos.",
                )
            )

        if profile and profile.credit_status == "self_reported_issues":
            factors.append(
                ScoreFactorResult(
                    "credit_issues_declared",
                    "Problemas crediticios declarados",
                    weights.get("credit_issues_declared", 0),
                    "El lead declaró problemas crediticios.",
                )
            )

        if rule_result and "non_affiliate_quota_restricted" in rule_result.segments:
            factors.append(
                ScoreFactorResult(
                    "non_affiliate_quota_restricted",
                    "No afiliado con cupo regulatorio restringido",
                    weights.get("non_affiliate_quota_restricted", 0),
                    "El cupo regulatorio 90/10 para no afiliados está temporalmente restringido.",
                )
            )

        if profile and profile.purchase_horizon == "exploring":
            factors.append(
                ScoreFactorResult(
                    "exploring_only",
                    "Solo exploración",
                    weights.get("exploring_only", 0),
                    "El lead está únicamente explorando opciones, sin intención inmediata.",
                )
            )

        rule_score_delta = rule_result.score_delta if rule_result else 0
        if rule_score_delta:
            factors.append(
                ScoreFactorResult(
                    "rule_engine_adjustment",
                    "Ajuste por reglas de negocio",
                    rule_score_delta,
                    "Ajuste calculado por el motor de reglas configurable.",
                )
            )

        raw_total = sum(f.contribution for f in factors)
        bounded_score = max(0, min(100, raw_total))
        grade = grade_for_score(bounded_score, thresholds)

        result = ScoreResult(score=round(bounded_score, 2), grade=grade, factors=factors)

        if persist:
            self._persist(lead, score_model, result, snapshot, trigger)
        return result

    def _persist(self, lead, score_model: ScoreModel, result: ScoreResult, snapshot: dict, trigger: str):
        if not score_model.pk:
            score_model.save()

        lead_score = LeadScore.objects.create(
            lead=lead,
            model=score_model,
            score=Decimal(str(result.score)),
            grade=result.grade,
            input_snapshot=snapshot,
            calculated_at=timezone.now(),
            trigger=trigger,
        )
        ScoreFactor.objects.bulk_create(
            [
                ScoreFactor(
                    lead_score=lead_score,
                    code=f.code,
                    label=f.label,
                    raw_value=f.raw_value,
                    contribution=Decimal(str(f.contribution)),
                    direction=f.direction,
                    explanation=f.explanation,
                )
                for f in result.factors
            ]
        )
        result.persisted = lead_score
        return lead_score


score_engine = ScoreEngine()
