"""Controlled question bank used for progressive profiling (spec 9.2/10.5).

Each question maps 1:1 to a `LeadProfile` field. Order matters: it defines
the default "value of information" ranking used when no smarter model is
plugged in. `critical` fields are the "datos mínimos" from spec 9.2.
"""

QUESTION_BANK = [
    {
        "code": "affiliation_status",
        "field_name": "affiliation_status",
        "text": "¿Estás afiliado a la caja de compensación?",
        "type": "single_choice",
        "options": [
            {"value": "affiliate", "label": "Sí, estoy afiliado"},
            {"value": "non_affiliate", "label": "No estoy afiliado"},
            {"value": "unknown", "label": "No estoy seguro"},
        ],
        "critical": True,
        "reason": "Determina prioridad regulatoria (regla 90/10) y elegibilidad de proyectos.",
    },
    {
        "code": "monthly_income_range",
        "field_name": "income_range",
        "text": "¿Cuál es el ingreso mensual aproximado de tu hogar?",
        "type": "single_choice",
        "options": [
            {"value": "up_to_2_smlv", "label": "Hasta 2 SMLV"},
            {"value": "2_4_smlv", "label": "Entre 2 y 4 SMLV"},
            {"value": "4_8_smlv", "label": "Entre 4 y 8 SMLV"},
            {"value": "over_8_smlv", "label": "Más de 8 SMLV"},
        ],
        "critical": True,
        "reason": "Determina compatibilidad de ingreso-precio con los proyectos activos.",
    },
    {
        "code": "desired_city",
        "field_name": "city",
        "text": "¿En qué ciudad o zona te gustaría comprar vivienda?",
        "type": "text",
        "critical": True,
        "reason": "Filtra proyectos por ubicación.",
    },
    {
        "code": "max_budget",
        "field_name": "max_budget",
        "text": "¿Cuál es tu presupuesto máximo aproximado para la vivienda?",
        "type": "number",
        "critical": True,
        "reason": "Filtra proyectos por rango de precio.",
    },
    {
        "code": "down_payment_status",
        "field_name": "has_down_payment",
        "text": "¿Cuentas con cuota inicial o ahorro programado?",
        "type": "boolean",
        "critical": True,
        "reason": "Determina capacidad financiera inmediata.",
    },
    {
        "code": "purchase_horizon",
        "field_name": "purchase_horizon",
        "text": "¿En cuánto tiempo te gustaría comprar vivienda?",
        "type": "single_choice",
        "options": [
            {"value": "0_3_months", "label": "En los próximos 3 meses"},
            {"value": "3_6_months", "label": "Entre 3 y 6 meses"},
            {"value": "6_12_months", "label": "Entre 6 y 12 meses"},
            {"value": "exploring", "label": "Solo estoy explorando"},
        ],
        "critical": True,
        "reason": "Este dato mejora la priorización comercial.",
    },
    {
        "code": "credit_status",
        "field_name": "credit_status",
        "text": "¿Cómo describirías tu situación crediticia actual?",
        "type": "single_choice",
        "options": [
            {"value": "self_reported_good", "label": "Buena, sin reportes negativos"},
            {"value": "self_reported_issues", "label": "Tengo algunos problemas crediticios"},
            {"value": "preapproved", "label": "Ya tengo preaprobación de crédito"},
            {"value": "not_evaluated", "label": "No lo he evaluado"},
        ],
        "critical": True,
        "reason": "Impacta la elegibilidad y el score.",
    },
    {
        "code": "contact_consent",
        "field_name": "__consent__",
        "text": "¿Nos autorizas a contactarte para hacerte seguimiento?",
        "type": "boolean",
        "critical": True,
        "reason": "Requerido por cumplimiento antes de continuar el contacto comercial.",
    },
    {
        "code": "dependents_count",
        "field_name": "dependents_count",
        "text": "¿Cuántas personas dependen económicamente de ti?",
        "type": "number",
        "critical": False,
        "reason": "Mejora la segmentación familiar.",
    },
    {
        "code": "employment_type",
        "field_name": "employment_type",
        "text": "¿Cuál es tu tipo de empleo actual?",
        "type": "text",
        "critical": False,
        "reason": "Mejora la explicación de recomendaciones.",
    },
    # ---- Extra, non-critical fields (spec: "the AI keeps collecting
    # additional information whenever possible" — public storefront chat) ----
    {
        "code": "first_home_buyer",
        "field_name": "first_home",
        "text": "¿Esta sería tu primera vivienda?",
        "type": "boolean",
        "critical": False,
        "reason": "Aplica a beneficios de primera vivienda y subsidios.",
    },
    {
        "code": "owns_home",
        "field_name": "owns_home",
        "text": "¿Actualmente eres propietario de una vivienda?",
        "type": "boolean",
        "critical": False,
        "reason": "Contexto adicional sobre la situación habitacional actual.",
    },
    {
        "code": "monthly_household_income_amount",
        "field_name": "monthly_household_income",
        "text": "¿Cuál es el ingreso mensual exacto de tu hogar (en pesos)?",
        "type": "number",
        "critical": False,
        "reason": "Precisa el ingreso más allá del rango declarado.",
    },
    {
        "code": "savings_status",
        "field_name": "has_savings",
        "text": "¿Tienes ahorros disponibles para la compra?",
        "type": "boolean",
        "critical": False,
        "reason": "Mejora la explicación de capacidad financiera.",
    },
    {
        "code": "savings_amount",
        "field_name": "savings_amount",
        "text": "¿Aproximadamente cuánto tienes ahorrado?",
        "type": "number",
        "critical": False,
        "reason": "Precisa la capacidad financiera inmediata.",
    },
    {
        "code": "subsidy_interest",
        "field_name": "subsidy_interest",
        "text": "¿Te interesaría aplicar a un subsidio de vivienda?",
        "type": "boolean",
        "critical": False,
        "reason": "Activa flujos de subsidio si aplica.",
    },
    {
        "code": "desired_property_type",
        "field_name": "desired_property_type",
        "text": "¿Qué tipo de vivienda prefieres (apartamento, casa, etc.)?",
        "type": "text",
        "critical": False,
        "reason": "Mejora la explicación de recomendaciones.",
    },
    {
        "code": "bedrooms_needed",
        "field_name": "bedrooms_needed",
        "text": "¿Cuántas habitaciones necesitas?",
        "type": "number",
        "critical": False,
        "reason": "Filtra por tipología disponible.",
    },
    {
        "code": "preferred_financial_entity",
        "field_name": "preferred_financial_entity",
        "text": "¿Tienes una entidad financiera de preferencia para el crédito?",
        "type": "text",
        "critical": False,
        "reason": "Contexto adicional para la etapa de crédito.",
    },
    {
        "code": "preferred_location",
        "field_name": "desired_location",
        "text": "¿Hay alguna zona o barrio en particular que prefieras?",
        "type": "text",
        "critical": False,
        "reason": "Refina la recomendación de proyectos por ubicación específica.",
    },
    {
        "code": "purchase_intent",
        "field_name": "purchase_intent",
        "text": "¿Qué tan decidido estás a comprar en este momento?",
        "type": "single_choice",
        "options": [
            {"value": "high", "label": "Muy decidido, listo para avanzar"},
            {"value": "medium", "label": "Interesado, evaluando opciones"},
            {"value": "low", "label": "Apenas explorando"},
        ],
        "critical": False,
        "reason": "Mejora la priorización comercial (alta intención declarada).",
    },
]

CRITICAL_FIELDS = [q["field_name"] for q in QUESTION_BANK if q["critical"]]


def question_by_code(code: str) -> dict | None:
    return next((q for q in QUESTION_BANK if q["code"] == code), None)
