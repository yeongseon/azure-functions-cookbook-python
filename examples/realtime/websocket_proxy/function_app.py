from __future__ import annotations

import hashlib
import hmac
import json
import os
from typing import Any
from urllib.parse import urlparse

import azure.functions as func

try:
    from pydantic import BaseModel, Field
except ImportError:

    class BaseModel:
        def __init__(self, **kwargs: object) -> None:
            for key, value in kwargs.items():
                setattr(self, key, value)

        def model_dump(self) -> dict[str, object]:
            return self.__dict__.copy()

    def Field(default: object = None, **_: object) -> object:
        return default


from azure_functions_logging import JsonFormatter, get_logger, setup_logging, with_context
from azure_functions_openapi import openapi
from azure_functions_validation import validate_http

setup_logging(format="json", functions_formatter=JsonFormatter())
logger = get_logger(__name__)
app = func.FunctionApp(http_auth_level=func.AuthLevel.ANONYMOUS)


class PublishRequest(BaseModel):
    user_id: str = Field(..., description="Connected user identifier")
    room: str = Field(..., description="Target group or room")
    message: str = Field(..., description="Payload to fan out")


def _build_webpubsub_client() -> Any:
    from azure.messaging.webpubsubservice import WebPubSubServiceClient

    connection_string = os.environ["WebPubSubConnectionString"]
    hub_name = os.getenv("WEBPUBSUB_HUB_NAME", "realtime-proxy")
    return WebPubSubServiceClient.from_connection_string(connection_string, hub=hub_name)


def _connection_string_parts() -> dict[str, str]:
    connection_string = os.environ["WebPubSubConnectionString"]
    pairs = (item.split("=", 1) for item in connection_string.split(";") if "=" in item)
    return {key.strip().lower(): value.strip() for key, value in pairs}


def _authenticated_user_id(req: func.HttpRequest) -> str | None:
    """Return the caller identity injected by App Service authentication (Easy Auth).

    ``X-MS-CLIENT-PRINCIPAL-ID`` is only trustworthy behind Easy Auth, which
    overwrites any client-sent value. ``WEBPUBSUB_DEV_USER_ID`` is a local-only
    stand-in; never set it in Azure.
    """
    principal_id = req.headers.get("x-ms-client-principal-id", "").strip()
    return principal_id or os.getenv("WEBPUBSUB_DEV_USER_ID", "").strip() or None


def _unauthenticated() -> func.HttpResponse:
    return func.HttpResponse(
        body=json.dumps({"error": "Authentication is required."}),
        status_code=401,
        mimetype="application/json",
    )


def _valid_upstream_signature(req: func.HttpRequest) -> bool:
    access_key = _connection_string_parts().get("accesskey", "")
    connection_id = req.headers.get("ce-connectionid", "")
    signatures = [
        item.strip().removeprefix("sha256=")
        for item in req.headers.get("ce-signature", "").split(",")
        if item.strip()
    ]
    if not (access_key and connection_id and signatures):
        return False
    expected = hmac.new(
        access_key.encode("utf-8"), connection_id.encode("utf-8"), hashlib.sha256
    ).hexdigest()
    return any(hmac.compare_digest(expected, signature) for signature in signatures)


@app.route(route="websocket/negotiate", methods=["POST"])
@with_context
def negotiate(req: func.HttpRequest, context: func.Context) -> func.HttpResponse:
    user_id = _authenticated_user_id(req)
    if user_id is None:
        return _unauthenticated()
    client = _build_webpubsub_client()
    token = client.get_client_access_token(
        user_id=user_id, roles=["webpubsub.joinLeaveGroup", "webpubsub.sendToGroup"]
    )
    logger.info("Issued Web PubSub access token", extra={"user_id": user_id})
    return func.HttpResponse(body=json.dumps(token), mimetype="application/json")


@app.route(route="websocket/publish", methods=["POST"])
@openapi(
    summary="Publish Web PubSub message",
    tags=["Realtime"],
    route="/api/websocket/publish",
    method="post",
)
@with_context
@validate_http(body=PublishRequest)
def publish(
    req: func.HttpRequest, body: PublishRequest, context: func.Context
) -> func.HttpResponse:
    user_id = _authenticated_user_id(req)
    if user_id is None:
        return _unauthenticated()
    if body.user_id != user_id:
        return func.HttpResponse(
            body=json.dumps({"error": "user_id does not match the authenticated user."}),
            status_code=403,
            mimetype="application/json",
        )
    client = _build_webpubsub_client()
    client.send_to_group(group=body.room, message=body.message, content_type="text/plain")
    logger.info(
        "Forwarded WebSocket message through Web PubSub",
        extra={"user_id": body.user_id, "room": body.room, "message_length": len(body.message)},
    )
    return func.HttpResponse(
        body=json.dumps({"status": "published", **body.model_dump()}), mimetype="application/json"
    )


@app.route(route="websocket/events", methods=["POST", "OPTIONS"])
@with_context
def handle_event(req: func.HttpRequest, context: func.Context) -> func.HttpResponse:
    if req.method == "OPTIONS":
        service_host = urlparse(_connection_string_parts().get("endpoint", "")).hostname or ""
        requested = [
            origin.strip().lower()
            for origin in req.headers.get("WebHook-Request-Origin", "").split(",")
        ]
        if not service_host or service_host.lower() not in requested:
            return func.HttpResponse(status_code=403)
        return func.HttpResponse(status_code=204, headers={"WebHook-Allowed-Origin": service_host})
    if not _valid_upstream_signature(req):
        logger.warning("Rejected Web PubSub upstream callback with invalid signature")
        return func.HttpResponse(status_code=401)
    event_type = req.headers.get("ce-type", "unknown")
    logger.info("Received Web PubSub upstream callback", extra={"event_type": event_type})
    return func.HttpResponse(
        body=json.dumps({"handled": True, "event_type": event_type}), mimetype="application/json"
    )
