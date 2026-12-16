"""Scheduled dispatch must skip invalid entries and keep dispatching the valid ones."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
import json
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
