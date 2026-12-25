"""Logging setup: console or JSON lines, with a run_id on every record."""

import contextvars
import json
import logging
import secrets
import sys
from datetime import UTC, datetime

from alcance.config import get_settings

# The current run's ID. A ContextVar stays correct across threads and async tasks.
_run_id: contextvars.ContextVar[str] = contextvars.ContextVar("run_id", default="-")


def new_run_id() -> str:
    """UTC timestamp plus a short random suffix, e.g. 20261224T101500Z-3fa9c1."""
    stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
    return f"{stamp}-{secrets.token_hex(3)}"


def set_run_id(run_id: str | None = None) -> str:
    """Start a new run (or reuse a given ID) and return it."""
    value = run_id or new_run_id()
    _run_id.set(value)
    return value


def get_run_id() -> str:
    """Return the current run's ID ('-' if no run has started)."""
    return _run_id.get()


class RunIdFilter(logging.Filter):
    """Attach the current run_id to every record that passes through the handler."""

    def filter(self, record: logging.LogRecord) -> bool:
        record.run_id = _run_id.get()
        return True


class JsonFormatter(logging.Formatter):
    """Format each record as one JSON object per line, easy to search and parse."""

    def format(self, record: logging.LogRecord) -> str:
        payload = {
            "ts": datetime.fromtimestamp(record.created, UTC).isoformat(timespec="milliseconds"),
            "level": record.levelname,
            "logger": record.name,
            "run_id": getattr(record, "run_id", "-"),
            "message": record.getMessage(),
        }
        if record.exc_info:
            payload["exception"] = self.formatException(record.exc_info)
        return json.dumps(payload, ensure_ascii=False)


def setup_logging() -> str:
    """Configure the root logger. Call once from an entry point; returns the run_id."""
    settings = get_settings()
    run_id = set_run_id()

    handler = logging.StreamHandler(sys.stdout)
    handler.set_name("alcance")  # lets us find and replace only our own handler
    handler.addFilter(RunIdFilter())  # on the handler, so records from every logger get it
    if settings.log_format == "json":
        handler.setFormatter(JsonFormatter())
    else:
        handler.setFormatter(
            logging.Formatter("%(asctime)s %(levelname)-8s [%(run_id)s] %(name)s: %(message)s")
        )

    root = logging.getLogger()
    for existing in list(root.handlers):  # remove our earlier handler, keep others (e.g. pytest's)
        if existing.get_name() == "alcance":
            root.removeHandler(existing)
    root.addHandler(handler)
    root.setLevel(settings.log_level)
    return run_id
