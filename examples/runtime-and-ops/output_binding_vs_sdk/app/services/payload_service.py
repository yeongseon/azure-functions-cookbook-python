from __future__ import annotations

import json

import azure.functions as func

# A Storage Queue message is limited to 64 KiB (48 KiB before base64 encoding), so cap the
# user-supplied field well below that and reject larger values up front.
MAX_TASK_LENGTH = 1_000


class PayloadTooLargeError(ValueError):
    """Raised when the request's ``task`` exceeds ``MAX_TASK_LENGTH`` characters."""


def build_payload(req: func.HttpRequest) -> dict[str, str]:
    try:
        body = req.get_json()
    except ValueError:
        body = {}

    if not isinstance(body, dict):
        body = {}

    task = str(body.get("task", "demo-task")).strip() or "demo-task"
    if len(task) > MAX_TASK_LENGTH:
        raise PayloadTooLargeError(f"task must be at most {MAX_TASK_LENGTH} characters")
    return {"task": task, "source": "recipe"}


def payload_too_large_response(error: PayloadTooLargeError) -> func.HttpResponse:
    return func.HttpResponse(
        body=json.dumps({"error": str(error)}),
        mimetype="application/json",
        status_code=413,
    )
