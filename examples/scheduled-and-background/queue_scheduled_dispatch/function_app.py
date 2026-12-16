from __future__ import annotations

import json
import os
from datetime import UTC, datetime
from typing import Any

import azure.functions as func
from azure_functions_logging import get_logger, setup_logging, with_context

setup_logging(format="json")
logger = get_logger(__name__)
app = func.FunctionApp()


def _load_schedule() -> list[object]:
    raw = os.getenv(
        "SCHEDULED_DISPATCHES_JSON",
        '[{"job_id":"dispatch-100","scheduled_for":"2026-04-17T12:00:00+00:00","destination":"reminder-emails","payload":{"recipient":"ada@example.com"}}]',
    )
    try:
        loaded = json.loads(raw)
    except ValueError:
        logger.error("SCHEDULED_DISPATCHES_JSON is not valid JSON; nothing dispatched")
        return []
    return loaded if isinstance(loaded, list) else []


def _due_message(item: Any, now: datetime) -> dict[str, object] | None:
    """Return the queue message for a due entry, or None if it is not due yet or is invalid."""
    try:
        scheduled_for = datetime.fromisoformat(str(item["scheduled_for"]))
        if scheduled_for.tzinfo is None:
            raise ValueError("scheduled_for needs a UTC offset, for example +00:00")
        if scheduled_for > now:
            return None
        return {
            "job_id": item["job_id"],
            "destination": item["destination"],
            "payload": item["payload"],
            "dispatched_at": now.isoformat(),
        }
    except (KeyError, TypeError, ValueError) as error:
        logger.warning("Skipping invalid schedule entry", extra={"reason": repr(error)})
        return None


@app.function_name(name="dispatch_due_messages")
@app.timer_trigger(schedule="0 */5 * * * *", arg_name="timer", run_on_startup=False)
@app.queue_output(
    arg_name="outbox", queue_name="scheduled-dispatch", connection="AzureWebJobsStorage"
)
@with_context
def dispatch_due_messages(
    timer: func.TimerRequest, outbox: func.Out[str], context: func.Context
) -> None:
    now = datetime.now(UTC)
    due_messages = [
        message for item in _load_schedule() if (message := _due_message(item, now)) is not None
    ]
    if due_messages:
        outbox.set(json.dumps(due_messages[0] if len(due_messages) == 1 else due_messages))

    logger.info(
        "Scheduled dispatch run complete",
        extra={
            "past_due": timer.past_due,
            "due_count": len(due_messages),
            "schedule_source": "storage-queue-visibility-timeout",
        },
    )
