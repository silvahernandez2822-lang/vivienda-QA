from django.db import models


class Role(models.TextChoices):
    ADMIN = "admin", "Administrador"
    OPERATIONS_MANAGER = "operations_manager", "Gerente de operaciones"
    SALES_MANAGER = "sales_manager", "Gerente comercial"
    ADVISOR = "advisor", "Asesor"
    MARKETING_ANALYST = "marketing_analyst", "Analista de marketing"
    DATA_ANALYST = "data_analyst", "Analista de datos"
    INTEGRATION_CLIENT = "integration_client", "Cliente de integración"
    AUDITOR = "auditor", "Auditor"
