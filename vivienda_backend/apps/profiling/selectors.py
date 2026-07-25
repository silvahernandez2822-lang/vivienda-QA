from apps.profiling.questions import CRITICAL_FIELDS, QUESTION_BANK


def missing_critical_fields(profile) -> list[str]:
    if profile is None:
        return list(CRITICAL_FIELDS)
    missing = []
    for field_name in CRITICAL_FIELDS:
        if field_name == "__consent__":
            continue
        value = getattr(profile, field_name, None)
        if value in (None, "", []):
            missing.append(field_name)
    return missing


def missing_questions(lead) -> list[dict]:
    profile = getattr(lead, "profile", None)
    consent_granted = lead.consents.filter(consent_type="marketing_contact", granted=True, revoked_at__isnull=True).exists()

    missing = []
    for question in QUESTION_BANK:
        if question["field_name"] == "__consent__":
            if not consent_granted:
                missing.append(question)
            continue
        value = getattr(profile, question["field_name"], None) if profile else None
        if value in (None, "", []):
            missing.append(question)
    return missing
