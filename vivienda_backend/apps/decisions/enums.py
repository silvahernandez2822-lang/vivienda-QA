from django.db import models


class DecisionType(models.TextChoices):
    REQUEST_MISSING_DATA = "request_missing_data", "Solicitar datos faltantes"
    RECOMMEND_PROJECTS = "recommend_projects", "Recomendar proyectos"
    SEND_TO_ADVISOR = "send_to_advisor", "Enviar a asesor"
    SCHEDULE_VISIT = "schedule_visit", "Agendar visita"
    ENROLL_NURTURE = "enroll_nurture", "Inscribir en nutrición"
    REPROFILE_LATER = "reprofile_later", "Reperfilar después"
    PAUSE_CONTACT = "pause_contact", "Pausar contacto"
    MARK_NOT_ELIGIBLE = "mark_not_eligible", "Marcar no elegible"
    MANUAL_REVIEW = "manual_review", "Revisión manual"


class DecisionStatus(models.TextChoices):
    ACTIVE = "active", "Activa"
    EXECUTED = "executed", "Ejecutada"
    OVERRIDDEN = "overridden", "Sobrescrita"
    SUPERSEDED = "superseded", "Reemplazada"
