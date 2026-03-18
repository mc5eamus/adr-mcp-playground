"""Structured JSON logging configuration.

Provides a JSON formatter, request-ID context propagation, and a
single entry point to configure logging for the application.
"""

import json
import logging
import os
from contextvars import ContextVar
from datetime import datetime, timezone
from typing import Protocol, runtime_checkable

# ContextVar for request-ID propagation across async boundaries
REQUEST_ID_CTX_VAR: ContextVar[str | None] = ContextVar(
    "request_id", default=None
)


@runtime_checkable
class LogFormatter(Protocol):
    """Pluggable formatter interface for structured log output."""

    def format_record(self, record: dict) -> str: ...


class LoggingFailure(Exception):
    """Raised when logging setup encounters an unrecoverable problem."""


class RequestIdFilter(logging.Filter):
    """Injects the current request_id into every log record."""

    def filter(self, record: logging.LogRecord) -> bool:
        record.request_id = REQUEST_ID_CTX_VAR.get()  # type: ignore[attr-defined]
        return True


class JsonFormatter(logging.Formatter):
    """Formats log records as single-line JSON objects."""

    def format(self, record: logging.LogRecord) -> str:
        log_entry: dict = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "request_id": getattr(record, "request_id", None),
        }

        if record.exc_info and record.exc_info[1] is not None:
            log_entry["exception"] = self.formatException(record.exc_info)

        # Merge any extra fields passed via `extra={...}`
        for key in ("step_number", "well_id", "source_well", "target_well",
                     "volume_ul", "duration_ms", "operation", "actor",
                     "action_type", "target_entity", "target_id", "status_code",
                     "method", "path"):
            value = getattr(record, key, None)
            if value is not None:
                log_entry[key] = value

        return json.dumps(log_entry, default=str)


def setupLogging() -> None:
    """Configure root logger with JSON formatter and request-ID filter."""
    log_level = os.getenv("LOG_LEVEL", "INFO")

    root_logger = logging.getLogger()
    root_logger.setLevel(log_level.upper())

    # Avoid duplicate handlers on repeated calls
    if any(isinstance(h, logging.StreamHandler) and
           isinstance(h.formatter, JsonFormatter)
           for h in root_logger.handlers):
        return

    handler = logging.StreamHandler()
    handler.setFormatter(JsonFormatter())
    handler.addFilter(RequestIdFilter())
    root_logger.addHandler(handler)

    # Quieten noisy third-party loggers
    logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
    logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)
