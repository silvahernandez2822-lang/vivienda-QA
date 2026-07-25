import uuid

from django.db import transaction

from apps.decisions.engine import decision_engine
from apps.decisions.enums import DecisionType
from apps.decisions.models import Decision
from apps.events.enums import EventType
from apps.events.services import emit_lead_event
from apps.leads.enums import LeadStatus
from apps.leads.models import Lead
from apps.leads.services import TransitionLeadStatusService
from apps.leads.timeline import build_lead_snapshot
from apps.recommendations.engine import recommender
from apps.rules.engine import rule_engine
from apps.scoring.engine import score_engine


class EvaluateLeadService:
    """Orchestrates rules -> score -> recommendations -> decision for a
    single lead, under a row lock to avoid concurrent contradictory
    decisions (spec section 11 / 27)."""

    def __init__(self, rule_engine=rule_engine, score_engine=score_engine, recommender=recommender, decision_engine=decision_engine):
        self.rule_engine = rule_engine
        self.score_engine = score_engine
        self.recommender = recommender
        self.decision_engine = decision_engine

    @transaction.atomic
    def execute(self, lead_id, trigger: str, correlation_id=None):
        correlation_id = correlation_id or uuid.uuid4()
        lead = Lead.objects.select_for_update().select_related("profile").get(id=lead_id)

        snapshot = build_lead_snapshot(lead)
        rule_result = self.rule_engine.evaluate(lead, snapshot)
        score = self.score_engine.calculate(lead, snapshot, rule_result, trigger)
        recommendation_results = self.recommender.generate(
            lead=lead, snapshot=snapshot, rule_result=rule_result, score=score, persist=False
        )
        decision_result = self.decision_engine.decide(
            lead=lead, snapshot=snapshot, rules=rule_result, score=score, recommendations=recommendation_results
        )

        # Persist recommendations now that the decision engine has seen them.
        run = self.recommender.generate(lead=lead, snapshot=snapshot, rule_result=rule_result, score=score, persist=True)
        emit_lead_event(
            lead=lead,
            event_type=EventType.LEAD_RECOMMENDATIONS_GENERATED,
            correlation_id=correlation_id,
            payload={"run_id": str(run.id), "count": run.recommendations.count()},
        )

        Decision.objects.filter(lead=lead, status=Decision.Status.ACTIVE).update(status=Decision.Status.SUPERSEDED)
        decision = Decision.objects.create(
            lead=lead,
            decision_type=decision_result.decision_type,
            score_snapshot=score.score if score else None,
            recommendation_run=run,
            reason_codes=decision_result.reason_codes,
            explanation=decision_result.explanation,
            next_action=decision_result.next_action,
            execute_at=decision_result.execute_at,
            decided_by="engine",
            engine_version=self.decision_engine.engine_version,
        )

        lead.current_score = score.score
        lead.current_score_grade = score.grade
        lead.current_decision = decision.decision_type
        lead.save(update_fields=["current_score", "current_score_grade", "current_decision", "updated_at"])

        # The engine graph goes rules -> score -> recommendations -> decision,
        # but the status machine (`apps.leads.state_machine`) only allows
        # SALES_READY, NURTURING or DISQUALIFIED to be reached *through*
        # QUALIFIED (PROFILED itself can only go to QUALIFIED or back to
        # PROFILING). A decision of send_to_advisor / enroll_nurture /
        # mark_not_eligible implies the lead has already cleared that gate —
        # advance the status machine accordingly so the downstream side
        # effects (assignment, nurture enrollment) have a valid transition to
        # land on. Without this, `assign_best_advisor` / `enroll_lead` would
        # raise `InvalidStatusTransitionError` and the lead would never reach
        # the advisor CRM / nurture flow despite the engine having decided so.
        _next_status_by_decision = {
            DecisionType.SEND_TO_ADVISOR: LeadStatus.SALES_READY,
            DecisionType.ENROLL_NURTURE: LeadStatus.NURTURING,
            DecisionType.MARK_NOT_ELIGIBLE: LeadStatus.DISQUALIFIED,
        }
        target = _next_status_by_decision.get(decision_result.decision_type)
        # QUALIFIED is reachable from both PROFILED and NURTURING (a lead
        # that was previously nurtured can re-qualify on a later
        # re-evaluation without a human ever touching its status).
        if target and lead.status in (LeadStatus.PROFILED, LeadStatus.NURTURING):
            TransitionLeadStatusService().execute(
                lead=lead, target_status=LeadStatus.QUALIFIED, correlation_id=correlation_id, reason="profile_evaluated"
            )
        if target and lead.status == LeadStatus.QUALIFIED:
            TransitionLeadStatusService().execute(
                lead=lead, target_status=target, correlation_id=correlation_id, reason=f"decision:{decision_result.decision_type}"
            )

        emit_lead_event(
            lead=lead,
            event_type=EventType.LEAD_SCORE_CALCULATED,
            correlation_id=correlation_id,
            payload={"score": float(score.score), "grade": score.grade},
        )
        emit_lead_event(
            lead=lead,
            event_type=EventType.LEAD_DECISION_MADE,
            correlation_id=correlation_id,
            payload={
                "decision_id": str(decision.id),
                "decision_type": decision.decision_type,
                "next_action": decision.next_action,
            },
        )

        transaction.on_commit(lambda: _dispatch_execute_decision(decision.id))
        return decision


def _dispatch_execute_decision(decision_id):
    from apps.decisions.tasks import execute_decision

    execute_decision.delay(str(decision_id))


class OverrideDecisionService:
    @transaction.atomic
    def execute(self, *, decision: Decision, user, new_next_action: str, reason: str):
        from apps.decisions.models import DecisionOverride

        previous_value = {"next_action": decision.next_action, "decision_type": decision.decision_type}
        decision.status = Decision.Status.OVERRIDDEN
        decision.save(update_fields=["status", "updated_at"])

        new_decision = Decision.objects.create(
            lead=decision.lead,
            decision_type=decision.decision_type,
            score_snapshot=decision.score_snapshot,
            recommendation_run=decision.recommendation_run,
            reason_codes=decision.reason_codes + ["MANUAL_OVERRIDE"],
            explanation=f"Override manual: {reason}",
            next_action=new_next_action,
            decided_by="advisor",
            engine_version=decision.engine_version,
        )
        DecisionOverride.objects.create(
            decision=decision,
            user=user,
            reason=reason,
            previous_value=previous_value,
            new_value={"next_action": new_next_action},
        )
        emit_lead_event(
            lead=decision.lead,
            event_type=EventType.LEAD_DECISION_MADE,
            actor_type="advisor",
            actor_id=str(user.id),
            payload={"decision_id": str(new_decision.id), "override_of": str(decision.id), "reason": reason},
        )
        return new_decision
