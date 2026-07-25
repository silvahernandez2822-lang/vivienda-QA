from django.db import models


class AffiliationStatus(models.TextChoices):
    AFFILIATE = "affiliate", "Afiliado"
    NON_AFFILIATE = "non_affiliate", "No afiliado"
    UNKNOWN = "unknown", "Desconocido"
    ELIGIBLE_TO_AFFILIATE = "eligible_to_affiliate", "Elegible para afiliarse"


class CreditStatus(models.TextChoices):
    UNKNOWN = "unknown", "Desconocido"
    NOT_EVALUATED = "not_evaluated", "No evaluado"
    SELF_REPORTED_GOOD = "self_reported_good", "Autodeclarado bueno"
    SELF_REPORTED_ISSUES = "self_reported_issues", "Autodeclarado con problemas"
    PREAPPROVED = "preapproved", "Preaprobado"
    NEEDS_RECOVERY = "needs_recovery", "Necesita recuperación"


class PurchaseHorizon(models.TextChoices):
    ZERO_TO_3 = "0_3_months", "0 a 3 meses"
    THREE_TO_6 = "3_6_months", "3 a 6 meses"
    SIX_TO_12 = "6_12_months", "6 a 12 meses"
    OVER_12 = "over_12_months", "Más de 12 meses"
    EXPLORING = "exploring", "Explorando"


class SourceType(models.TextChoices):
    LEAD_ANSWER = "lead_answer", "Respuesta del lead"
    CHANNEL_PAYLOAD = "channel_payload", "Payload del canal"
    ADVISOR = "advisor", "Asesor"
    BUSINESS_RULE = "business_rule", "Regla de negocio"
    AI_INFERENCE = "ai_inference", "Inferencia de IA"
    EXTERNAL_SERVICE = "external_service", "Servicio externo"
    HISTORICAL_DATA = "historical_data", "Dato histórico"
