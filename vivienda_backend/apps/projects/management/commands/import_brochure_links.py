import csv

from django.core.management.base import BaseCommand, CommandError

from apps.projects.models import Project


class Command(BaseCommand):
    help = (
        "Imports brochure_url/virtual_tour_url per project code from a CSV "
        "exported from the catalog spreadsheet (spec section 23). "
        "Expected columns: code,brochure_url,virtual_tour_url"
    )

    def add_arguments(self, parser):
        parser.add_argument("csv_path", type=str)

    def handle(self, *args, **options):
        path = options["csv_path"]
        try:
            with open(path, newline="", encoding="utf-8") as fh:
                reader = csv.DictReader(fh)
                updated = 0
                for row in reader:
                    updated += Project.objects.filter(code=row["code"]).update(
                        brochure_url=row.get("brochure_url", ""),
                        virtual_tour_url=row.get("virtual_tour_url", ""),
                    )
        except FileNotFoundError as exc:
            raise CommandError(f"File not found: {path}") from exc

        self.stdout.write(self.style.SUCCESS(f"Updated brochure/virtual tour links for {updated} projects."))
