"""Imports the real Colsubsidio housing-project catalog (brochure + virtual
tour links) into `apps.projects.Project`, so the public storefront (and
eventually the internal CRM) never hardcodes project data.

Source file: an Excel workbook with two sheets —
  * "Links brochure": UBICACIÓN | PROYECTO | LINKS BROCHURES | STATUS
  * "360":            UBICACIÓN | PROYECTO | LINK 360

Both sheets use Excel's "merged cell" convention: the location column is
only filled on the first row of each group and left blank (None) for the
following rows that belong to the same location. We forward-fill it while
reading each sheet independently, then merge both sheets by project name
(case-insensitive), since the two sheets don't list projects in the exact
same order/groups.

Rows named "MULTIPROYECTO" / "REVISTA" are marketing collaterals, not real
housing projects, and are skipped.

Usage:
    python manage.py import_projects_catalog
    python manage.py import_projects_catalog --path "C:\\path\\to\\catalog.xlsx"
    python manage.py import_projects_catalog --dry-run
"""
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError
from django.utils.text import slugify

from apps.projects.enums import ProjectStatus
from apps.projects.models import Project

DEFAULT_CATALOG_PATH = Path(__file__).resolve().parents[2] / "catalog_data" / "links_brochures.xlsx"

SKIP_PROJECT_NAMES = {"MULTIPROYECTO", "REVISTA"}

# UBICACIÓN (as written in the source workbook) -> department, for the
# `Project.department` field required by the existing CRM data model.
LOCATION_TO_DEPARTMENT = {
    "CIUDADELA MAIPORÉ": "Bogotá D.C.",
    "CIUDADELA CALLE 80": "Bogotá D.C.",
    "BOGOTÁ": "Bogotá D.C.",
    "TOCANCIPÁ": "Cundinamarca",
    "CHÍA": "Cundinamarca",
    "GIRADOT": "Cundinamarca",
    "RICAURTE": "Cundinamarca",
    "UBATE": "Cundinamarca",
}

STATUS_MAP = {
    "aprobado": ProjectStatus.ACTIVE,
    "activo": ProjectStatus.ACTIVE,
    "pausado": ProjectStatus.PAUSED,
    "agotado": ProjectStatus.SOLD_OUT,
    "cerrado": ProjectStatus.CLOSED,
    "borrador": ProjectStatus.DRAFT,
}


def _clean(value):
    if value is None:
        return ""
    return str(value).strip()


def _first_url(raw: str) -> str:
    """Some `LINK 360` cells contain several URLs separated by newlines
    (one per apartment type / amenities). We keep the first one as the
    project's primary virtual tour URL and store the rest in `metadata`."""
    if not raw or raw.strip().upper() in ("N/A", "NA", ""):
        return ""
    first = raw.strip().splitlines()[0].strip()
    return first if first.lower().startswith("http") else ""


def _all_urls(raw: str) -> list[str]:
    if not raw or raw.strip().upper() in ("N/A", "NA", ""):
        return []
    return [line.strip() for line in raw.strip().splitlines() if line.strip().lower().startswith("http")]


def _read_sheet_rows(ws):
    """Forward-fills the first column (location) and yields
    (location, project_name, *rest) tuples, skipping the header row."""
    rows = list(ws.iter_rows(values_only=True))[1:]
    current_location = ""
    for row in rows:
        location_cell = _clean(row[0])
        if location_cell:
            current_location = location_cell
        project_name = _clean(row[1])
        if not project_name:
            continue
        yield current_location, project_name, row[2:]


class Command(BaseCommand):
    help = "Imports the Colsubsidio housing project catalog (brochures + virtual tours) from the source Excel workbook."

    def add_arguments(self, parser):
        parser.add_argument("--path", type=str, default=str(DEFAULT_CATALOG_PATH), help="Path to the catalog .xlsx file.")
        parser.add_argument("--dry-run", action="store_true", help="Parse and print the catalog without writing to the database.")

    def handle(self, *args, **options):
        try:
            import openpyxl
        except ImportError as exc:  # pragma: no cover
            raise CommandError("openpyxl is required: pip install openpyxl") from exc

        path = Path(options["path"])
        if not path.exists():
            raise CommandError(f"Catalog file not found: {path}")

        wb = openpyxl.load_workbook(str(path), data_only=True)
        catalog: dict[str, dict] = {}

        if "Links brochure" in wb.sheetnames:
            for location, name, rest in _read_sheet_rows(wb["Links brochure"]):
                if name.upper() in SKIP_PROJECT_NAMES:
                    continue
                brochure_url = _clean(rest[0]) if len(rest) > 0 else ""
                status_label = _clean(rest[1]) if len(rest) > 1 else ""
                entry = catalog.setdefault(name.upper(), {"name": name, "location": location})
                entry["location"] = entry.get("location") or location
                entry["brochure_url"] = brochure_url
                entry["status_label"] = status_label

        if "360" in wb.sheetnames:
            for location, name, rest in _read_sheet_rows(wb["360"]):
                if name.upper() in SKIP_PROJECT_NAMES:
                    continue
                link_360_raw = _clean(rest[0]) if len(rest) > 0 else ""
                entry = catalog.setdefault(name.upper(), {"name": name, "location": location})
                entry["location"] = entry.get("location") or location
                entry["virtual_tour_url"] = _first_url(link_360_raw)
                entry["virtual_tour_urls"] = _all_urls(link_360_raw)

        if not catalog:
            raise CommandError("No projects were parsed from the catalog. Check the sheet names/columns.")

        dry_run = options["dry_run"]
        created_count = 0
        updated_count = 0

        for key in sorted(catalog):
            data = catalog[key]
            name = data["name"].title().replace("De ", "de ")
            location = data.get("location", "")
            department = LOCATION_TO_DEPARTMENT.get(location.upper(), "Cundinamarca")
            status_label = (data.get("status_label") or "aprobado").strip().lower()
            status = STATUS_MAP.get(status_label, ProjectStatus.ACTIVE)
            slug = slugify(name)
            code = slug.upper().replace("-", "_")

            self.stdout.write(
                f"{'[dry-run] ' if dry_run else ''}{name} | {location} -> {department} | status={status} | "
                f"brochure={'yes' if data.get('brochure_url') else 'no'} | 360={'yes' if data.get('virtual_tour_url') else 'no'}"
            )
            if dry_run:
                continue

            defaults = {
                "name": name,
                "status": status,
                "city": location.title() if location else "",
                "department": department,
                "locality_or_municipality": location.title() if location else "",
                "brochure_url": data.get("brochure_url", "") or "",
                "virtual_tour_url": data.get("virtual_tour_url", "") or "",
                "metadata": {
                    "source": "colsubsidio_catalog_xlsx",
                    "virtual_tour_urls": data.get("virtual_tour_urls", []),
                    "raw_location": location,
                },
            }

            # Match by `slug` (a stable natural key for "same project"), not
            # `code`: earlier demo seed data may have used a slightly
            # different code convention (e.g. "BOSQUE_ARRAYAN" vs this
            # command's "BOSQUE_DE_ARRAYAN") for the exact same project name/
            # slug, and `code`/`slug` both carry unique constraints, so we
            # never want to *insert* a second row for an already-seeded
            # project — always update it in place instead, preserving its
            # existing `code` (other rows may already reference it).
            existing = Project.objects.filter(slug=slug).first()
            if existing:
                for field_name, value in defaults.items():
                    setattr(existing, field_name, value)
                existing.save()
                updated_count += 1
            else:
                Project.objects.create(code=code, slug=slug, **defaults)
                created_count += 1

        if not dry_run:
            self.stdout.write(self.style.SUCCESS(f"Catalog import complete: {created_count} created, {updated_count} updated."))
