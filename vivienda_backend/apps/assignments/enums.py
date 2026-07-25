from django.db import models


class AssignmentStatus(models.TextChoices):
    PENDING = "pending", "Pendiente"
    ACCEPTED = "accepted", "Aceptada"
    COMPLETED = "completed", "Completada"
    REASSIGNED = "reassigned", "Reasignada"
    EXPIRED = "expired", "Expirada"
