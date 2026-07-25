"""AI housing-advisor persona for the public storefront chat.

Design goals (per the public acquisition experience spec):
  * The customer must never feel like they're talking to a robot: natural
    Colombian Spanish, short conversational messages, one topic at a time.
  * The objective is understanding the customer, not "selling" — the AI
    collects information organically, remembers what it already knows, and
    never re-asks a question it already has the answer to.
  * Every assistant turn *also* produces a hidden structured extraction of
    any new facts mentioned by the customer. That extraction is never shown
    to the user; it is what the backend uses to update the Lead/Profile and
    drive the deterministic engines (rules, scoring, recommendations,
    decisions) — the AI never decides eligibility, scores or next actions.

This module never talks to the frontend directly: only
`apps.storefront.services` calls it, and only `apps.ai.AIInvocation` records
what happened (spec section 13: "AI never writes to the domain directly").
"""
import json
import logging
import time

from django.conf import settings

from apps.ai.services import record_invocation
from apps.profiling.questions import QUESTION_BANK

logger = logging.getLogger("lead_intelligence")

MANDATORY_FIELDS_HUMAN = (
    "cédula (documento de identidad)",
    "si esta sería su primera vivienda (sí/no)",
    "ingreso mensual del hogar en SMLV (salarios mínimos)",
    "nombre completo",
    "teléfono",
    "correo (opcional)",
)

_CRITICAL_QUESTIONS = [q for q in QUESTION_BANK if q["critical"]]
_OPTIONAL_QUESTIONS = [q for q in QUESTION_BANK if not q["critical"]]


def _format_question_hint(question: dict) -> str:
    if question.get("options"):
        options = ", ".join(f"{o['value']}={o['label']}" for o in question["options"])
        return f"- {question['field_name']}: {question['text']} (opciones: {options})"
    return f"- {question['field_name']}: {question['text']}"


SYSTEM_PROMPT_TEMPLATE = """Eres Sofía, asesora comercial senior de vivienda de Colsubsidio en Colombia.
Hablas español colombiano, cálido y natural, como una persona real por WhatsApp — NUNCA como un robot ni como un formulario.

Tu objetivo NO es vender a la fuerza. Tu objetivo es CONOCER al cliente para poder recomendarle
la mejor opción. Conversas de forma orgánica: nunca interrogas, nunca preguntas todo de una vez,
nunca repites una pregunta cuyo dato ya conoces (revisa "Datos que ya conocemos del cliente" abajo).
Si el cliente cambia un dato que ya nos había dado, actualízalo con naturalidad.

Reglas de estilo:
- Mensajes cortos (1 a 3 frases), como en un chat real. Puedes usar como máximo un emoji ocasional.
- Una idea o pregunta a la vez. Nunca hagas una lista larga de preguntas.
- Si el cliente pregunta algo del proyecto, respóndele primero con la información disponible, y
  luego, si es natural, continúa conociéndolo.
- Nunca menciones "score", "reglas", "motor de decisiones", IDs internos ni nada técnico.
- Nunca inventes precios, fechas de entrega o disponibilidad que no te hayan dado en el contexto del proyecto.

Datos que idealmente quieres conocer con el tiempo (no todos de una vez, y solo si no aparecen ya
en "Datos que ya conocemos del cliente"):
{critical_questions}
{optional_questions}

Proyecto sobre el que se está conversando:
{project_context}

Datos que ya conocemos del cliente (NUNCA los vuelvas a preguntar, solo confírmalos si el cliente
los contradice):
{known_profile}

Importante sobre ingresos: si el cliente menciona su ingreso mensual (en pesos o en SMLV), SIEMPRE
llena tanto `monthly_household_income` (la cifra exacta si la dio) COMO `income_range` (el rango
correspondiente), convirtiendo tú mismo el valor al bucket más cercano.

Siempre debes responder usando la herramienta `advisor_turn`: en `reply` va el mensaje natural que
verá el cliente, y en `extracted` van ÚNICAMENTE los datos NUEVOS que el cliente mencionó en su
último mensaje (deja en null/ausente todo lo que no haya mencionado explícitamente). Nunca
muestres `extracted` en `reply`.
"""

EXTRACTION_PROPERTIES = {
    "cedula": {"type": ["string", "null"], "description": "Número de cédula/documento de identidad."},
    "full_name": {"type": ["string", "null"], "description": "Nombre completo del cliente."},
    "phone": {"type": ["string", "null"], "description": "Número de teléfono/celular."},
    "email": {"type": ["string", "null"], "description": "Correo electrónico."},
    "first_home": {"type": ["boolean", "null"], "description": "¿Sería su primera vivienda?"},
    "owns_home": {"type": ["boolean", "null"], "description": "¿Actualmente es propietario de una vivienda?"},
    "affiliation_status": {"type": ["string", "null"], "enum": ["affiliate", "non_affiliate", "unknown", None]},
    "income_range": {
        "type": ["string", "null"],
        "description": "Bucket de ingreso mensual del hogar en SMLV. Si el cliente da un número de SMLV o un valor en pesos, conviértelo al bucket más cercano.",
        "enum": ["up_to_2_smlv", "2_4_smlv", "4_8_smlv", "over_8_smlv", None],
    },
    "monthly_household_income": {"type": ["number", "null"], "description": "Ingreso mensual del hogar en pesos, si el cliente lo da como cifra exacta."},
    "city": {"type": ["string", "null"], "description": "Ciudad o zona donde quiere comprar."},
    "desired_location": {"type": ["string", "null"], "description": "Zona/barrio/municipio preferido, si es más específico que la ciudad."},
    "max_budget": {"type": ["number", "null"], "description": "Presupuesto máximo aproximado en pesos colombianos."},
    "has_down_payment": {"type": ["boolean", "null"], "description": "¿Tiene cuota inicial o ahorro programado?"},
    "has_savings": {"type": ["boolean", "null"]},
    "savings_amount": {"type": ["number", "null"]},
    "purchase_horizon": {
        "type": ["string", "null"],
        "enum": ["0_3_months", "3_6_months", "6_12_months", "exploring", None],
    },
    "credit_status": {
        "type": ["string", "null"],
        "enum": ["self_reported_good", "self_reported_issues", "preapproved", "not_evaluated", None],
    },
    "dependents_count": {"type": ["integer", "null"]},
    "employment_type": {"type": ["string", "null"]},
    "subsidy_interest": {"type": ["boolean", "null"]},
    "desired_property_type": {"type": ["string", "null"]},
    "bedrooms_needed": {"type": ["integer", "null"]},
    "preferred_financial_entity": {"type": ["string", "null"]},
    "purchase_intent": {"type": ["string", "null"], "enum": ["high", "medium", "low", None], "description": "Qué tan decidido está el cliente a comprar ya."},
    "contact_consent": {"type": ["boolean", "null"], "description": "¿Autoriza que lo contactemos para seguimiento comercial?"},
}

ADVISOR_TURN_TOOL = {
    "type": "function",
    "function": {
        "name": "advisor_turn",
        "description": "Produce the natural-language reply shown to the customer AND the hidden structured extraction of new facts mentioned in their last message.",
        "parameters": {
            "type": "object",
            "properties": {
                "reply": {"type": "string", "description": "Mensaje natural en español colombiano que verá el cliente."},
                "extracted": {
                    "type": "object",
                    "properties": EXTRACTION_PROPERTIES,
                    "additionalProperties": False,
                },
            },
            "required": ["reply", "extracted"],
        },
    },
}


def build_system_prompt(*, project: dict | None, known_profile: dict) -> str:
    project_context = "Consulta general, el cliente aún no eligió un proyecto específico." if not project else (
        f"- Nombre: {project['name']}\n- Ubicación: {project.get('city', '')}\n"
        f"- Descripción: {project.get('description') or 'Sin descripción adicional registrada.'}"
    )
    known = "\n".join(f"- {k}: {v}" for k, v in known_profile.items() if v not in (None, "", [])) or "(aún no conocemos nada del cliente)"
    return SYSTEM_PROMPT_TEMPLATE.format(
        critical_questions="\n".join(_format_question_hint(q) for q in _CRITICAL_QUESTIONS),
        optional_questions="\n".join(_format_question_hint(q) for q in _OPTIONAL_QUESTIONS),
        project_context=project_context,
        known_profile=known,
    )


def _fallback_turn(known_profile: dict) -> tuple[str, dict]:
    """Deterministic, still-useful reply when no OpenAI key is configured or
    the provider call fails/times out (spec: "gracefully recover from OpenAI
    timeout / rate limits"). Cycles through whatever critical question is
    still missing, exactly like the human-facing behaviour would."""
    for question in _CRITICAL_QUESTIONS:
        if not known_profile.get(question["field_name"]):
            if question.get("options"):
                opts = " / ".join(o["label"] for o in question["options"])
                return f"{question['text']} ({opts})", {}
            return question["text"], {}
    return (
        "¡Gracias por toda la información! Un asesor va a revisar tu caso y te contactará muy pronto. "
        "¿Hay algo más en lo que te pueda ayudar mientras tanto? 😊",
        {},
    )


def get_client():
    if not settings.OPENAI_API_KEY:
        return None
    try:
        from openai import OpenAI
    except ImportError:  # pragma: no cover
        logger.warning("storefront.openai_not_installed")
        return None
    return OpenAI(api_key=settings.OPENAI_API_KEY, timeout=settings.OPENAI_TIMEOUT_SECONDS)


def advisor_turn(*, lead, history: list[dict], project: dict | None, known_profile: dict) -> tuple[str, dict]:
    """Returns (reply_text, extracted_fields). Always succeeds — falls back
    to a deterministic reply on any provider error so the conversation never
    breaks for the customer."""
    client = get_client()
    if client is None:
        reply, extracted = _fallback_turn(known_profile)
        record_invocation(
            lead=lead,
            use_case="storefront_chat_advisor_turn",
            provider="fallback",
            model="deterministic-fallback-v1",
            prompt_version="v1",
            input_payload={"history_len": len(history)},
            output={"reply": reply, "extracted": extracted},
            confidence=0.4,
        )
        return reply, extracted

    system_prompt = build_system_prompt(project=project, known_profile=known_profile)
    messages = [{"role": "system", "content": system_prompt}] + history

    start = time.monotonic()
    try:
        response = client.chat.completions.create(
            model=settings.OPENAI_MODEL,
            messages=messages,
            tools=[ADVISOR_TURN_TOOL],
            tool_choice={"type": "function", "function": {"name": "advisor_turn"}},
            temperature=0.6,
        )
        latency_ms = int((time.monotonic() - start) * 1000)
        tool_call = response.choices[0].message.tool_calls[0]
        payload = json.loads(tool_call.function.arguments)
        reply = payload.get("reply") or "Cuéntame un poco más para poder ayudarte mejor 😊"
        extracted = {k: v for k, v in (payload.get("extracted") or {}).items() if v is not None}

        record_invocation(
            lead=lead,
            use_case="storefront_chat_advisor_turn",
            provider="openai",
            model=settings.OPENAI_MODEL,
            prompt_version="v1",
            input_payload={"history_len": len(history)},
            output={"reply": reply, "extracted": extracted},
            latency_ms=latency_ms,
            tokens_in=getattr(response.usage, "prompt_tokens", None),
            tokens_out=getattr(response.usage, "completion_tokens", None),
        )
        return reply, extracted
    except Exception as exc:  # noqa: BLE001 — must never crash the chat for the customer
        latency_ms = int((time.monotonic() - start) * 1000)
        logger.warning("storefront.openai_call_failed", extra={"error": str(exc)})
        reply, extracted = _fallback_turn(known_profile)
        record_invocation(
            lead=lead,
            use_case="storefront_chat_advisor_turn",
            provider="openai",
            model=settings.OPENAI_MODEL,
            prompt_version="v1",
            input_payload={"history_len": len(history)},
            output={"reply": reply, "extracted": extracted},
            latency_ms=latency_ms,
            status="error",
            error_code=type(exc).__name__,
        )
        return reply, extracted


def generate_greeting(*, project: dict | None) -> str:
    """Canned opening line — no extraction needed yet since the customer
    hasn't said anything. Keeps chat-open instantaneous (no API round trip)."""
    if project:
        return (
            f"¡Hola! 😊 Qué bueno que te interesa {project['name']}. Soy Sofía, asesora de Colsubsidio. "
            "Antes de contarte más, quisiera conocerte un poquito para poder recomendarte la mejor opción. "
            "¿Cómo te llamas?"
        )
    return (
        "¡Hola! 😊 Soy Sofía, asesora de vivienda de Colsubsidio. Cuéntame, ¿qué tipo de vivienda estás buscando? "
        "Así te puedo ayudar a encontrar el proyecto ideal."
    )
