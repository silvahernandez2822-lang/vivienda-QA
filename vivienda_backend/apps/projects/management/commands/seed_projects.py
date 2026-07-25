from decimal import Decimal

from django.core.management.base import BaseCommand
from django.utils.text import slugify

from apps.projects.enums import ProjectStatus
from apps.projects.models import Project

# Catalog per spec section 7.7: "La base suministrada incluye proyectos como
# Versalles, Pamplona, La Macarena, Monguí, Bosque de Arrayán, Bosque de
# Turpial, Inari, Payandé, Karakali, Araucaria, Los Nogales y Verde Esperanza."
# Brochure/virtual-tour URLs are intentionally left blank here; load them
# with `import_brochure_links` from the catalog spreadsheet, never hardcoded.
PROJECTS = [
    {"code": "VERSALLES", "name": "Versalles", "city": "Bogotá", "min_price": 130_000_000, "max_price": 220_000_000, "min_income": 1_600_000, "max_income": 6_000_000},
    {"code": "PAMPLONA", "name": "Pamplona", "city": "Bogotá", "min_price": 140_000_000, "max_price": 230_000_000, "min_income": 1_800_000, "max_income": 6_500_000},
    {"code": "LA_MACARENA", "name": "La Macarena", "city": "Bogotá", "min_price": 150_000_000, "max_price": 260_000_000, "min_income": 2_000_000, "max_income": 7_000_000},
    {"code": "MONGUI", "name": "Monguí", "city": "Chía", "min_price": 160_000_000, "max_price": 270_000_000, "min_income": 2_200_000, "max_income": 7_500_000},
    {"code": "BOSQUE_ARRAYAN", "name": "Bosque de Arrayán", "city": "Cajicá", "min_price": 170_000_000, "max_price": 280_000_000, "min_income": 2_200_000, "max_income": 8_000_000},
    {"code": "BOSQUE_TURPIAL", "name": "Bosque de Turpial", "city": "Cajicá", "min_price": 165_000_000, "max_price": 275_000_000, "min_income": 2_100_000, "max_income": 7_800_000},
    {"code": "INARI", "name": "Inari", "city": "Bogotá", "min_price": 155_000_000, "max_price": 250_000_000, "min_income": 2_000_000, "max_income": 7_200_000},
    {"code": "PAYANDE", "name": "Payandé", "city": "Girardot", "min_price": 120_000_000, "max_price": 200_000_000, "min_income": 1_500_000, "max_income": 5_500_000},
    {"code": "KARAKALI", "name": "Karakali", "city": "Bogotá", "min_price": 145_000_000, "max_price": 240_000_000, "min_income": 1_900_000, "max_income": 6_800_000},
    {"code": "ARAUCARIA", "name": "Araucaria", "city": "Bogotá", "min_price": 135_000_000, "max_price": 225_000_000, "min_income": 1_700_000, "max_income": 6_200_000},
    {"code": "LOS_NOGALES", "name": "Los Nogales", "city": "Bogotá", "min_price": 175_000_000, "max_price": 290_000_000, "min_income": 2_300_000, "max_income": 8_200_000},
    {"code": "VERDE_ESPERANZA", "name": "Verde Esperanza", "city": "Soacha", "min_price": 110_000_000, "max_price": 190_000_000, "min_income": 1_400_000, "max_income": 5_000_000},
]


class Command(BaseCommand):
    help = "Seeds the initial housing project catalog (spec section 7.7 / 23)."

    def handle(self, *args, **options):
        created_count = 0
        for data in PROJECTS:
            _, created = Project.objects.update_or_create(
                code=data["code"],
                defaults={
                    "name": data["name"],
                    "slug": slugify(data["name"]),
                    "status": ProjectStatus.ACTIVE,
                    "city": data["city"],
                    "department": "Cundinamarca" if data["city"] != "Girardot" else "Tolima",
                    "min_price": Decimal(data["min_price"]),
                    "max_price": Decimal(data["max_price"]),
                    "min_income": Decimal(data["min_income"]),
                    "max_income": Decimal(data["max_income"]),
                    "allows_non_affiliates": True,
                    "affiliate_priority": True,
                    "available_units": 40,
                },
            )
            created_count += int(created)
        self.stdout.write(self.style.SUCCESS(f"Seeded {len(PROJECTS)} projects ({created_count} created)."))
