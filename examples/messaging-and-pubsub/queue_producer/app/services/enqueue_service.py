from __future__ import annotations

import json
from typing import Any

# A Storage Queue message holds 64 KiB of base64 text, which is 48 KiB before encoding.
MAX_QUEUE_MESSAGE_BYTES = 48 * 1024


def fits_in_queue(message: dict[str, Any]) -> bool:
    """Measure the message as the Functions host stores it: indented and not ASCII-escaped."""
    stored = json.dumps(message, indent=2, ensure_ascii=False).replace("\n", "\r\n")
    return len(stored.encode("utf-8", "surrogatepass")) <= MAX_QUEUE_MESSAGE_BYTES


def validate_payload(payload: dict[str, Any]) -> tuple[bool, str]:
    task_type = payload.get("task_type")
    if not isinstance(task_type, str) or not task_type.strip():
        return False, "Field 'task_type' is required and must be a non-empty string."

    task_payload = payload.get("payload", {})
    if not isinstance(task_payload, dict):
        return False, "Field 'payload' must be an object if provided."

    return True, ""


def build_queue_message(payload: dict[str, Any], message_id: str) -> dict[str, Any]:
    return {
        "message_id": message_id,
        "task_type": payload["task_type"],
        "payload": payload.get("payload", {}),
    }
