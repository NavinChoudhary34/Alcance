"""Tests for src/alcance/logging_config.py."""

import json
import logging
import re
import sys

from alcance.logging_config import (
    JsonFormatter,
    RunIdFilter,
    get_run_id,
    new_run_id,
    set_run_id,
    setup_logging,
)

# Example: 20261224T101500Z-3fa9c1
RUN_ID_PATTERN = re.compile(r"^\d{8}T\d{6}Z-[0-9a-f]{6}$")


def make_record(message="hello", level=logging.INFO, args=(), exc_info=None):
    """Build a LogRecord by hand, without involving any logger or handler."""
    return logging.LogRecord(
        name="alcance.test",
        level=level,
        pathname=__file__,
        lineno=1,
        msg=message,
        args=args,
        exc_info=exc_info,
    )


def last_line(captured_output):
    """Return the last non-empty line of captured output."""
    return captured_output.strip().splitlines()[-1]


# --- run ids ---------------------------------------------------------------


def test_new_run_id_has_the_expected_format():
    assert RUN_ID_PATTERN.match(new_run_id())


def test_new_run_ids_are_unique():
    assert len({new_run_id() for _ in range(50)}) == 50


def test_set_run_id_uses_a_given_value():
    assert set_run_id("my-run") == "my-run"
    assert get_run_id() == "my-run"


def test_set_run_id_generates_one_when_not_given():
    assert RUN_ID_PATTERN.match(set_run_id())


# --- filter and formatter -----------------------------------------------------


def test_filter_adds_the_current_run_id_to_the_record():
    set_run_id("run-1")
    record = make_record()

    assert RunIdFilter().filter(record) is True  # True means "keep this record"
    assert record.run_id == "run-1"


def test_json_formatter_produces_valid_json_with_the_expected_fields():
    record = make_record("loaded %d rows", args=(250,))
    record.run_id = "run-1"

    data = json.loads(JsonFormatter().format(record))

    assert data["message"] == "loaded 250 rows"
    assert data["level"] == "INFO"
    assert data["logger"] == "alcance.test"
    assert data["run_id"] == "run-1"
    assert data["ts"].endswith("+00:00")  # timestamps are in UTC


def test_json_formatter_falls_back_when_the_record_has_no_run_id():
    data = json.loads(JsonFormatter().format(make_record()))

    assert data["run_id"] == "-"


def test_json_formatter_keeps_non_ascii_text_readable():
    # Outreach messages will be in Hindi, Tamil, Bengali and more
    output = JsonFormatter().format(make_record("नमस्ते"))

    assert "नमस्ते" in output  # not escaped to \u0928...
    assert json.loads(output)["message"] == "नमस्ते"


def test_json_formatter_includes_exception_details():
    try:
        raise ValueError("boom")
    except ValueError:
        record = make_record("failed", level=logging.ERROR, exc_info=sys.exc_info())

    data = json.loads(JsonFormatter().format(record))

    assert "ValueError: boom" in data["exception"]


# --- setup_logging ------------------------------------------------------------


def test_setup_logging_writes_json_lines_with_the_run_id(clean_env, monkeypatch, capsys):
    monkeypatch.setenv("LOG_FORMAT", "json")
    monkeypatch.setenv("LOG_LEVEL", "INFO")

    run_id = setup_logging()
    logging.getLogger("alcance.pipeline.step").info("hello %s", "world")

    data = json.loads(last_line(capsys.readouterr().out))
    assert data["message"] == "hello world"
    assert data["run_id"] == run_id
    assert data["logger"] == "alcance.pipeline.step"


def test_setup_logging_console_format_shows_the_run_id(clean_env, monkeypatch, capsys):
    monkeypatch.setenv("LOG_FORMAT", "console")

    run_id = setup_logging()
    logging.getLogger("alcance.test").info("plain text line")

    line = last_line(capsys.readouterr().out)
    assert f"[{run_id}]" in line
    assert "plain text line" in line


def test_setup_logging_respects_the_log_level(clean_env, monkeypatch, capsys):
    monkeypatch.setenv("LOG_LEVEL", "WARNING")

    setup_logging()
    logger = logging.getLogger("alcance.test")
    logger.info("this should be hidden")
    logger.warning("this should be shown")

    output = capsys.readouterr().out
    assert "this should be hidden" not in output
    assert "this should be shown" in output


def test_calling_setup_logging_twice_does_not_duplicate_output(clean_env, capsys):
    setup_logging()
    setup_logging()
    logging.getLogger("alcance.test").info("only once")

    ours = [h for h in logging.getLogger().handlers if h.get_name() == "alcance"]
    assert len(ours) == 1
    assert capsys.readouterr().out.count("only once") == 1
