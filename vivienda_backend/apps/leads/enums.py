from django.db import models


class LeadStatus(models.TextChoices):
    NEW = "new", "Nuevo"
    CAPTURED = "captured", "Capturado"
    IDENTIFIED = "identified", "Identificado"
    PROFILING = "profiling", "En perfilamiento"
    PROFILED = "profiled", "Perfilado"
    QUALIFIED = "qualified", "Calificado"
    NURTURING = "nurturing", "En nutrición"
    SALES_READY = "sales_ready", "Listo para asesor"
    ASSIGNED = "assigned", "Asignado"
    APPOINTMENT_SCHEDULED = "appointment_scheduled", "Cita agendada"
    VISITED = "visited", "Visita realizada"
    NEGOTIATION = "negotiation", "Negociación"
    WON = "won", "Venta"
    LOST = "lost", "Perdido"
    DISQUALIFIED = "disqualified", "No elegible"
    DORMANT = "dormant", "Inactivo"


class LeadTemperature(models.TextChoices):
    COLD = "cold", "Frío"
    WARM = "warm", "Tibio"
    HOT = "hot", "Caliente"


class IdentityType(models.TextChoices):
    EMAIL = "email", "Email"
    PHONE = "phone", "Teléfono"
    WHATSAPP = "whatsapp", "WhatsApp"
    META = "meta", "Meta lead ID"
    GOOGLE = "google", "Google lead ID"
    PORTAL = "portal", "Portal ID"
    CRM = "crm", "CRM ID"
    DOCUMENT_HASH = "document_hash", "Documento cifrado/hash"


class Channel(models.TextChoices):
    META_ADS = "meta_ads", "Meta Ads"
    GOOGLE_ADS = "google_ads", "Google Ads"
    WHATSAPP = "whatsapp", "WhatsApp"
    LANDING = "landing", "Landing page"
    PORTAL = "portal", "Portal inmobiliario"
    CONTACT_CENTER = "contact_center", "Contact center"
    QR = "qr", "QR"
    FAIR = "fair", "Feria"
    REFERRAL = "referral", "Referido"
    ORGANIC = "organic", "Orgánico"


class ConsentType(models.TextChoices):
    MARKETING_CONTACT = "marketing_contact", "Contacto de marketing"
    DATA_PROCESSING = "data_processing", "Tratamiento de datos"
    WHATSAPP_TEMPLATES = "whatsapp_templates", "Plantillas de WhatsApp"


class OutcomeLabel(models.TextChoices):
    WON = "won", "Venta"
    LOST_NO_CAPACITY = "lost_no_capacity", "Perdido - sin capacidad"
    LOST_CREDIT = "lost_credit", "Perdido - crédito"
    LOST_NO_CONTACT = "lost_no_contact", "Perdido - sin contacto"
    LOST_PROJECT_MISMATCH = "lost_project_mismatch", "Perdido - sin proyecto compatible"
    LOST_TIMING = "lost_timing", "Perdido - tiempos"
    LOST_NON_AFFILIATE_LIMIT = "lost_non_affiliate_limit", "Perdido - cupo no afiliado"
    LOST_COMPETITOR = "lost_competitor", "Perdido - competencia"
    STILL_NURTURING = "still_nurturing", "Aún en nutrición"
