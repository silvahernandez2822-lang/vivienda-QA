"""RFC 9457 (Problem Details for HTTP APIs) compatible exception handling."""
import uuid

from rest_framework.views import exception_handler as drf_exception_handler

PROBLEM_BASE_URI = "https://api.leadintelligence.local/errors/"


class DomainError(Exception):
    """Base class for business-rule violations raised by services.

    `error_code` maps to a stable, documented Problem Details `type`
    fragment (e.g. "invalid-status-transition").
    """

    error_code = "domain-error"
    title = "Domain error"
    status_code = 400

    def __init__(self, detail=None, errors=None):
        self.detail = detail or self.title
        self.errors = errors or {}
        super().__init__(self.detail)


def problem_detail_exception_handler(exc, context):
    response = drf_exception_handler(exc, context)
    request = context.get("request")
    correlation_id = getattr(request, "correlation_id", None) or str(uuid.uuid4())

    if isinstance(exc, DomainError):
        payload = {
            "type": PROBLEM_BASE_URI + exc.error_code,
            "title": exc.title,
            "status": exc.status_code,
            "detail": str(exc.detail),
            "instance": request.path if request else "",
            "correlation_id": correlation_id,
        }
        if exc.errors:
            payload["errors"] = exc.errors
        from rest_framework.response import Response

        return Response(payload, status=exc.status_code)

    if response is not None:
        detail = response.data
        errors = None
        title = "Validation error" if response.status_code == 400 else "Request error"
        if isinstance(detail, dict):
            errors = detail
            detail_text = "One or more fields are invalid." if response.status_code == 400 else str(detail)
        elif isinstance(detail, list):
            errors = {"non_field_errors": detail}
            detail_text = "One or more fields are invalid."
        else:
            detail_text = str(detail)

        response.data = {
            "type": PROBLEM_BASE_URI + ("validation-error" if response.status_code == 400 else "request-error"),
            "title": title,
            "status": response.status_code,
            "detail": detail_text,
            "instance": request.path if request else "",
            "correlation_id": correlation_id,
            **({"errors": errors} if errors else {}),
        }
    return response
