"""Thin, explicitly-fallback-capable wrapper for AI-assisted use cases that
are allowed to be non-deterministic (spec section 13): structured-answer
extraction, intent classification, conversation summaries, next-question
selection support and natural-language explanations. Everything here must
degrade gracefully to a deterministic fallback with no live provider.
"""
import time

from django.utils import timezone

from apps.ai.models import AIInvocation
from apps.ai.redaction import hash_input, redact_payload


def record_invocation(
    *,
    lead,
    use_case,
    provider,
    model,
    prompt_version,
    input_payload,
    output,
    confidence=None,
    latency_ms=None,
    tokens_in=None,
    tokens_out=None,
    status="success",
    error_code="",
):
    return AIInvocation.objects.create(
        lead=lead,
        use_case=use_case,
        provider=provider,
        model=model,
        prompt_version=prompt_version,
        input_hash=hash_input(input_payload),
        input_redacted=redact_payload(input_payload),
        output=output,
        confidence=confidence,
        latency_ms=latency_ms,
        tokens_in=tokens_in,
        tokens_out=tokens_out,
        status=status,
        error_code=error_code,
    )


def summarize_conversation(lead, conversation) -> dict:
    """Deterministic fallback summary (no live LLM wired for the MVP): joins
    the last inbound messages. Swap the body for a real provider call while
    keeping the AIInvocation logging contract identical."""
    start = time.monotonic()
    messages = list(conversation.messages.order_by("-sent_at")[:10])
    summary_text = " | ".join(m.content for m in reversed(messages) if m.content)[:500]
    output = {"summary": summary_text or "Sin mensajes suficientes para resumir."}

    record_invocation(
        lead=lead,
        use_case="conversation_summary",
        provider="fallback",
        model="deterministic-fallback-v1",
        prompt_version="v1",
        input_payload={"conversation_id": str(conversation.id)},
        output=output,
        confidence=0.5,
        latency_ms=int((time.monotonic() - start) * 1000),
    )
    return output
