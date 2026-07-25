import os

from django.core.asgi import get_asgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "vivienda_backend.settings.local")

application = get_asgi_application()
