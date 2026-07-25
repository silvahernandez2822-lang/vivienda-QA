"""Identity normalization helpers used across capture, deduplication and
profiling. Kept dependency-free (no external phonenumbers lib) so the MVP
works offline; swap for `phonenumbers` in a later iteration if needed.
"""
import hashlib
import re


def normalize_phone(raw_value: str, default_country_code: str = "57") -> str:
    """Best-effort E.164 normalization for Colombian numbers by default."""
    if not raw_value:
        return ""
    digits = re.sub(r"[^\d+]", "", raw_value.strip())
    if digits.startswith("+"):
        return digits
    digits = digits.lstrip("0")
    if len(digits) == 10:  # local Colombian mobile number without country code
        return f"+{default_country_code}{digits}"
    return f"+{digits}"


def normalize_email(raw_value: str) -> str:
    if not raw_value:
        return ""
    return raw_value.strip().lower()


def hash_document(document_number: str, document_type: str = "", salt: str = "") -> str:
    """Irreversible hash used to compare document numbers without storing
    them in plain text, per the platform's privacy requirements."""
    if not document_number:
        return ""
    raw = f"{salt}:{document_type}:{document_number.strip()}".encode("utf-8")
    return hashlib.sha256(raw).hexdigest()
