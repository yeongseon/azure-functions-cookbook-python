import json
import logging

import azure.functions as func
from azure_functions_logging import with_context
from azure_functions_openapi.decorator import openapi
from pydantic import ValidationError

from app.schemas.webhooks import WebhookAcceptedResponse, WebhookEvent
from app.services.webhook_service import get_webhook_secret, verify_signature, webhook_store

webhooks_blueprint = func.Blueprint()  # type: ignore[no-untyped-call]

# Raised for a body that is not a valid event (schema mismatch or non-string field names).
INVALID_EVENT_ERRORS = (ValidationError, TypeError)


# ---------------------------------------------------------------------------
# POST /api/webhooks/inbound — receive inbound webhook events
# ---------------------------------------------------------------------------


@openapi(
    summary="Receive inbound webhook",
    description=(
        "Accepts a webhook event for asynchronous processing. "
        "Returns 202 when the delivery is accepted."
    ),
    tags=["webhooks"],
    requests=WebhookEvent,
    responses={
        202: {
            "description": "Webhook accepted for processing",
            "content": {"application/json": {"schema": WebhookAcceptedResponse}},
        },
        400: {"description": "Invalid request payload"},
        401: {"description": "Invalid webhook signature"},
        422: {"description": "Request validation error"},
    },
)
@webhooks_blueprint.route(
    route="webhooks/inbound",
    methods=["POST"],
    auth_level=func.AuthLevel.FUNCTION,
)
@with_context(strict=True)
def receive_webhook(
    req: func.HttpRequest,
    context: func.Context,
) -> func.HttpResponse:
    # --- Signature verification (must run before body parsing) ---
    try:
        secret = get_webhook_secret()
    except RuntimeError:
        return func.HttpResponse(
            body=json.dumps({"error": "Webhook signing secret not configured"}),
            mimetype="application/json",
            status_code=503,
        )

    signature = req.headers.get("X-Signature", "")
    payload = req.get_body()
    if len(payload) > 1024 * 1024:
        return func.HttpResponse(
            body=json.dumps({"error": "Request body too large"}),
            mimetype="application/json",
            status_code=413,
        )
    if not verify_signature(payload, signature, secret):
        logging.warning("Webhook signature verification failed")
        return func.HttpResponse(
            body=json.dumps({"error": "Invalid signature"}),
            mimetype="application/json",
            status_code=401,
        )
    # --- Body validation (after auth) ---
    try:
        raw = req.get_json()
    except ValueError:
        return func.HttpResponse(
            body=json.dumps({"error": "Invalid JSON body"}),
            mimetype="application/json",
            status_code=400,
        )

    try:
        event = WebhookEvent(**raw) if isinstance(raw, dict) else WebhookEvent.model_validate(raw)
    except INVALID_EVENT_ERRORS:
        return func.HttpResponse(
            body=json.dumps({"error": "Validation error"}),
            mimetype="application/json",
            status_code=422,
        )

    event_type = event.event_type
    source = event.source
    logging.info("Webhook verified: body_bytes=%d", len(payload))

    entry = webhook_store.record(event_type, source)
    return func.HttpResponse(
        body=WebhookAcceptedResponse(**entry).model_dump_json(),
        mimetype="application/json",
        status_code=202,
    )
