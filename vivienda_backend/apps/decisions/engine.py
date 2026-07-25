"""Next-best-action decision engine (spec section 7.12).

Order of decision (spec):
1. Compliance and consent.
2. Missing critical data.
3. Regulatory rules (hard blocks).
4. Basic eligibility.
5. Compatibility with projects.
6. Score.
7. Advisor availability.
8. Channel/schedule preference.

This engine is intentionally deterministic: AI can *propose* recommendations
or explanations upstream, but this final decision is rule-based so it stays
auditable (spec section 13).
"""
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional

from django.conf import settings

from apps.decisions.enums import DecisionType


@dataclass
class DecisionResult:
    decision_type: str
    next_action: str
    explanation: str
    reason_codes: list = field(default_factory=list)
    execute_at: Optional[datetime] = None
    segment: Optional[str] = None

    def with_segment(self, segment: str) -> "DecisionResult":
        self.reason_codes = list(self.reason_codes) + [f"SEGMENT_{segment.upper()}"]
        self.segment = segment
        return self


class DecisionEngine:
    engine_version = "decision_engine_v1"

    def decide(self, *, lead, snapshot: dict, rules, score, recommendations) -> DecisionResult:
        # 1. Compliance and consent.
        consents = snapshot.get("consents", {})
        if consents.get("marketing_contact") is False:
            return DecisionResult(
                decision_type=DecisionType.PAUSE_CONTACT,
                next_action="pause_contact",
                explanation="El lead no ha otorgado consentimiento de contacto vigente.",
                reason_codes=["NO_ACTIVE_CONSENT"],
            )

        # 2. Missing critical data.
        from apps.profiling.selectors import missing_critical_fields

        profile = getattr(lead, "profile", None)
        missing = missing_critical_fields(profile)
        if missing:
            return DecisionResult(
                decision_type=DecisionType.REQUEST_MISSING_DATA,
                next_action="continue_profiling",
                explanation=f"Faltan datos mínimos para calificar al lead: {', '.join(missing)}.",
                reason_codes=[f"MISSING_{f.upper()}" for f in missing],
            )

        # 3. Regulatory / hard-block rules.
        if rules and rules.hard_block:
            return DecisionResult(
                decision_type=DecisionType.MARK_NOT_ELIGIBLE,
                next_action="mark_not_eligible",
                explanation="Una regla de negocio determinó que el lead no es elegible por ahora.",
                reason_codes=rules.reason_codes or ["HARD_BLOCK_RULE"],
            )

        # 4 & 5. Basic eligibility / project compatibility.
        eligible_recommendations = [r for r in (recommendations or []) if getattr(r, "eligible", False)]
        if not eligible_recommendations:
            segment = (rules.segments[0] if rules and rules.segments else "no_compatible_project")
            return DecisionResult(
                decision_type=DecisionType.ENROLL_NURTURE,
                next_action="enroll_nurture",
                explanation="No se identificó ningún proyecto compatible en este momento.",
                reason_codes=["NO_COMPATIBLE_PROJECT"],
            ).with_segment(segment)

        # 6. Score-based routing.
        thresholds = settings.LEAD_SCORE_THRESHOLDS
        score_value = float(score.score) if score else 0

        if score_value >= thresholds["sales_ready"]:
            return DecisionResult(
                decision_type=DecisionType.SEND_TO_ADVISOR,
                next_action="assign_advisor",
                explanation="El lead alcanzó el score mínimo y cuenta con al menos un proyecto elegible.",
                reason_codes=["SCORE_ABOVE_SALES_READY_THRESHOLD"],
            )

        if score_value >= thresholds["priority_profiling"]:
            return DecisionResult(
                decision_type=DecisionType.RECOMMEND_PROJECTS,
                next_action="present_recommendations",
                explanation="El lead tiene un score medio; se recomienda perfilamiento adicional prioritario.",
                reason_codes=["SCORE_IN_PRIORITY_RANGE"],
            )

        if score_value >= thresholds["nurture_active"]:
            return DecisionResult(
                decision_type=DecisionType.ENROLL_NURTURE,
                next_action="enroll_nurture",
                explanation="El score del lead sugiere nutrición activa antes de pasar a asesor.",
                reason_codes=["SCORE_IN_NURTURE_RANGE"],
            ).with_segment("insufficient_income")

        return DecisionResult(
            decision_type=DecisionType.REPROFILE_LATER,
            next_action="schedule_reprofile",
            explanation="El score es bajo; se reintentará el perfilamiento más adelante.",
            reason_codes=["SCORE_BELOW_MINIMUM"],
        )


decision_engine = DecisionEngine()
