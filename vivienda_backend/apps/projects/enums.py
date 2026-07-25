from django.db import models


class ProjectStatus(models.TextChoices):
    DRAFT = "draft", "Borrador"
    ACTIVE = "active", "Activo"
    PAUSED = "paused", "Pausado"
    SOLD_OUT = "sold_out", "Agotado"
    CLOSED = "closed", "Cerrado"


class EligibilityRuleType(models.TextChoices):
    MIN_INCOME = "min_income", "Ingreso mínimo"
    MAX_BUDGET = "max_budget", "Presupuesto máximo"
    MIN_BUDGET = "min_budget", "Presupuesto mínimo"
    LOCATION = "location", "Ubicación deseada"
    AFFILIATION = "affiliation", "Afiliación"
    PURCHASE_HORIZON = "purchase_horizon", "Plazo de compra"
    DOWN_PAYMENT_CAPACITY = "down_payment_capacity", "Capacidad de cuota inicial"
    SUBSIDY = "subsidy", "Subsidio esperado"
    HOUSEHOLD_TYPE = "household_type", "Tipo de hogar"
    AVAILABILITY = "availability", "Disponibilidad actual"


class RuleOperator(models.TextChoices):
    EQ = "eq", "Igual"
    NEQ = "neq", "Distinto"
    GTE = "gte", "Mayor o igual"
    LTE = "lte", "Menor o igual"
    GT = "gt", "Mayor"
    LT = "lt", "Menor"
    IN = "in", "En lista"
    CONTAINS = "contains", "Contiene"
    EXISTS = "exists", "Existe"
