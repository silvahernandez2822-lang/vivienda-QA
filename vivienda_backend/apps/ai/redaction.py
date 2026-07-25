"""PII minimization helpers used before sending any payload to an AI
provider (spec section 13, "Reglas de seguridad para IA")."""
import hashlib

SENSITIVE_KEYS = {"phone", "email", "document", "document_number", "primary_phone", "primary_email"}


def redact_payload(payload: dict) -> dict:
    redacted = {}
    for key, value in (payload or {}).items():
        if key in SENSITIVE_KEYS and value:
            redacted[key] = f"redacted:{hashlib.sha256(str(value).encode()).hexdigest()[:12]}"
        else:
            redacted[key] = value
    return redacted


def hash_input(payload: dict) -> str:
    import json

    return hashlib.sha256(json.dumps(payload, sort_keys=True, default=str).encode()).hexdigest()
