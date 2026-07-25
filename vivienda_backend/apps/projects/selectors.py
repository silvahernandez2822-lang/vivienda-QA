from apps.projects.enums import ProjectStatus
from apps.projects.models import Project


def active_projects():
    return Project.objects.filter(status=ProjectStatus.ACTIVE)


def project_by_code(code: str):
    return Project.objects.filter(code=code).first()


def project_by_slug(slug: str):
    return Project.objects.filter(slug=slug).first()
