import json
import logging
from datetime import datetime, timezone


class JsonFormatter(logging.Formatter):
    """Minimal structured JSON log formatter.

    Emits the minimum fields recommended by the observability spec:
    timestamp, level, service, environment, correlation_id, event.
    """

    def format(self, record):
        payload = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "service": "lead-intelligence-api",
            "logger": record.name,
            "event": record.getMessage(),
        }
        for extra_field in ("correlation_id", "lead_id", "duration_ms"):
            if hasattr(record, extra_field):
                payload[extra_field] = getattr(record, extra_field)
        if record.exc_info:
            payload["exc_info"] = self.formatException(record.exc_info)
        return json.dumps(payload, default=str)
