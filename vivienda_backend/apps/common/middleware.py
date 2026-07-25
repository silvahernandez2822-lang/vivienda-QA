import uuid

CORRELATION_HEADER = "X-Correlation-ID"


class CorrelationIdMiddleware:
    """Ensures every request/response pair carries an `X-Correlation-ID`.

    The correlation id is used across the platform (logs, LeadEvent,
    RuleExecution, AIInvocation, ...) to trace a single business operation
    across synchronous requests and asynchronous Celery tasks.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        correlation_id = request.headers.get(CORRELATION_HEADER) or str(uuid.uuid4())
        request.correlation_id = correlation_id
        response = self.get_response(request)
        response[CORRELATION_HEADER] = correlation_id
        return response
