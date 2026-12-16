"""Scheduled dispatch must skip invalid entries and keep dispatching the valid ones."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
import json
import logging
from types import SimpleNamespace
from typing import Any

import pytest

from tests._isolation import load_example_module

EXAMPLE = "scheduled-and-background/queue_scheduled_dispatch"


class _Out:
    def __init__(self) -> None:
        self.value: str | None = None

    def set(self, value: str) -> None:
        self.value = value


def _entry(job_id: str, scheduled_for: str) -> dict[str, Any]:
    return {
        "job_id": job_id,
        "scheduled_for": scheduled_for,
        "destination": "reminder-emails",
        "payload": {},
    }


def _dispatch(monkeypatch: pytest.MonkeyPatch, schedule: str) -> list[str]:
    monkeypatch.setenv("SCHEDULED_DISPATCHES_JSON", schedule)
    module = load_example_module(EXAMPLE)
    handler = next(
        f.get_user_function()
        for f in module.app.get_functions()
        if f.get_function_name() == "dispatch_due_messages"
    )
    outbox = _Out()
    handler(
        timer=SimpleNamespace(past_due=False),
        outbox=outbox,
        context=SimpleNamespace(invocation_id="test", function_name="dispatch_due_messages"),
    )
    if outbox.value is None:
        return []
    sent = json.loads(outbox.value)
    return [message["job_id"] for message in (sent if isinstance(sent, list) else [sent])]


_PAST = (datetime.now(UTC) - timedelta(hours=1)).isoformat()
_FUTURE = (datetime.now(UTC) + timedelta(hours=1)).isoformat()


@pytest.mark.parametrize(
    "invalid_entry",
    [
        _entry("naive", "2020-01-01T00:00:00"),
        _entry("bad-date", "tomorrow"),
        {"job_id": "missing-key"},
        "not-an-object",
    ],
)
def test_invalid_entry_is_skipped_and_valid_entries_are_dispatched(
    monkeypatch: pytest.MonkeyPatch, invalid_entry: object
) -> None:
    schedule = json.dumps([invalid_entry, _entry("due", _PAST), _entry("later", _FUTURE)])

    assert _dispatch(monkeypatch, schedule) == ["due"]


def test_malformed_schedule_json_dispatches_nothing_without_failing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    assert _dispatch(monkeypatch, "not json") == []


def _warnings(caplog: pytest.LogCaptureFixture, text: str) -> list[logging.LogRecord]:
    return [r for r in caplog.records if r.levelno == logging.WARNING and text in r.getMessage()]


@pytest.mark.parametrize(
    "future_entry",
    [
        {"job_id": "j", "scheduled_for": _FUTURE, "payload": {}},
        {"job_id": "j", "scheduled_for": _FUTURE, "destination": "d"},
        {"scheduled_for": _FUTURE, "destination": "d", "payload": {}},
    ],
)
def test_invalid_future_entry_is_reported_before_it_is_due(
    monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture, future_entry: object
) -> None:
    caplog.set_level(logging.WARNING)

    sent = _dispatch(monkeypatch, json.dumps([future_entry, _entry("due", _PAST)]))

    assert sent == ["due"]
    assert len(_warnings(caplog, "Skipping invalid schedule entry")) == 1


@pytest.mark.parametrize("schedule", ['{"job_id": "secret-job"}', '"text"', "42", "null"])
def test_non_array_schedule_is_logged_without_its_content(
    monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture, schedule: str
) -> None:
    caplog.set_level(logging.WARNING)

    assert _dispatch(monkeypatch, schedule) == []

    assert len(_warnings(caplog, "must be a JSON array")) == 1
    assert "secret-job" not in caplog.text
