"""Declarative, configurable, deterministic rule engine.

Rules are stored in the database as `RuleDefinition` (condition + consequence
JSON, per spec section 7.9). This engine evaluates every active rule against
a lead snapshot, in priority order, and returns matched consequences plus a
full audit trail (`RuleExecution`) — never silently.
"""
import time
from dataclasses import dataclass, field

from django.utils import timezone

from apps.rules.metrics import business_metrics_snapshot
from apps.rules.models import RuleDefinition, RuleExecution

OPERATORS = {
    "eq": lambda actual, expected: actual == expected,
    "neq": lambda actual, expected: actual != expected,
    "gte": lambda actual, expected: actual is not None and actual >= expected,
    "lte": lambda actual, expected: actual is not None and actual <= expected,
    "gt": lambda actual, expected: actual is not None and actual > expected,
    "lt": lambda actual, expected: actual is not None and actual < expected,
    "in": lambda actual, expected: actual in expected,
    "contains": lambda actual, expected: expected in (actual or []),
    "exists": lambda actual, expected: (actual is not None) == bool(expected),
}


def _resolve_field(snapshot: dict, dotted_path: str):
    value = snapshot
    for part in dotted_path.split("."):
        if isinstance(value, dict):
            value = value.get(part)
        else:
            return None
    return value


def _evaluate_condition_node(node: dict, snapshot: dict) -> bool:
    if "all" in node:
        return all(_evaluate_condition_node(child, snapshot) for child in node["all"])
    if "any" in node:
        return any(_evaluate_condition_node(child, snapshot) for child in node["any"])
    if "not" in node:
        return not _evaluate_condition_node(node["not"], snapshot)

    field_name = node["field"]
    operator = node["operator"]
    expected_value = node.get("value")
    actual_value = _resolve_field(snapshot, field_name)
    comparator = OPERATORS.get(operator)
    if comparator is None:
        return False
    try:
        return bool(comparator(actual_value, expected_value))
    except TypeError:
        return False


@dataclass
class RuleEvaluationResult:
    matched_rules: list = field(default_factory=list)
    score_delta: float = 0.0
    decisions: list = field(default_factory=list)
    blockers: list = field(default_factory=list)
    reason_codes: list = field(default_factory=list)
    segments: list = field(default_factory=list)
    hard_block: bool = False
    executions: list = field(default_factory=list)


class RuleEngine:
    def evaluate(self, lead, snapshot: dict, persist: bool = True) -> RuleEvaluationResult:
        enriched_snapshot = dict(snapshot)
        enriched_snapshot["metrics"] = {**snapshot.get("metrics", {}), **business_metrics_snapshot()}

        result = RuleEvaluationResult()
        now = timezone.now()
        active_rules = RuleDefinition.objects.filter(active=True, effective_from__lte=now).exclude(
            effective_until__lt=now
        )

        for rule in active_rules:
            start = time.monotonic()
            matched = _evaluate_condition_node(rule.condition, enriched_snapshot)
            elapsed_ms = int((time.monotonic() - start) * 1000)

            execution = RuleExecution(
                lead=lead,
                rule=rule,
                rule_version=rule.version,
                input_snapshot=enriched_snapshot,
                matched=matched,
                result=rule.consequence if matched else {},
                execution_time_ms=elapsed_ms,
            )
            if persist and lead.pk:
                execution.save()
            result.executions.append(execution)

            if matched:
                consequence = rule.consequence or {}
                result.matched_rules.append(rule.code)
                if "score_delta" in consequence:
                    result.score_delta += float(consequence["score_delta"])
                if consequence.get("decision"):
                    result.decisions.append(consequence["decision"])
                if consequence.get("segment"):
                    result.segments.append(consequence["segment"])
                if consequence.get("reason_code"):
                    result.reason_codes.append(consequence["reason_code"])
                if consequence.get("blocker"):
                    result.blockers.append(consequence["blocker"])
                if consequence.get("hard_block"):
                    result.hard_block = True

        return result


rule_engine = RuleEngine()
