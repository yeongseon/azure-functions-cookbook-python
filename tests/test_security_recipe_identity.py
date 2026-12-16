"""Regression coverage for #623: caller-supplied identity and Key Vault references.

* tenant_isolation took the tenant from ``X-Tenant-ID`` before the token claim,
  accepted unsigned (``alg: none``) tokens and echoed raw input in errors.
* websocket_proxy minted client tokens for any ``x-user-id`` header and answered
  the upstream callback without checking origin or signature.
* secretless_keyvault reported an unresolved ``@Microsoft.KeyVault(...)``
  reference as a loaded secret.

Runs the registered handlers in-process; no host, network or Azure resource.
"""

from __future__ import annotations

import base64
from collections.abc import Callable
import hashlib
import hmac
import json
import os
from types import ModuleType, SimpleNamespace
from typing import cast
from unittest.mock import MagicMock, patch

import azure.functions as func
import pytest

from tests._isolation import load_example_module

TENANT_EXAMPLE = "security-and-tenancy/tenant_isolation"
WEBSOCKET_EXAMPLE = "realtime/websocket_proxy"
KEYVAULT_EXAMPLE = "security-and-tenancy/secretless_keyvault"
ACCESS_KEY = "test-access-key"
CONNECTION_STRING = f"Endpoint=https://demo.webpubsub.azure.com;AccessKey={ACCESS_KEY};Version=1.0;"
CONTEXT = SimpleNamespace(invocation_id="offline", function_name="test")


def _segment(data: dict[str, str]) -> str:
    return base64.urlsafe_b64encode(json.dumps(data).encode()).rstrip(b"=").decode()


def _bearer(tenant: str, alg: str = "RS256") -> str:
    return f"Bearer {_segment({'alg': alg})}.{_segment({'tid': tenant})}.sig"


def _request(
    method: str = "POST", headers: dict[str, str] | None = None, body: bytes = b"{}"
) -> func.HttpRequest:
    return func.HttpRequest(
        method=method,
        url="http://localhost/api/test",
        headers={"Content-Type": "application/json", **(headers or {})},
        params={},
        body=body,
    )


def _tenant_handler() -> Callable[..., func.HttpResponse]:
    module = load_example_module(TENANT_EXAMPLE)
    return cast(
        Callable[..., func.HttpResponse], module.query_tenant_invoices.build().get_user_function()
    )


def _tenant_call(headers: dict[str, str]) -> func.HttpResponse:
    return _tenant_handler()(req=_request(headers=headers), context=None)


def test_tenant_header_is_ignored_by_default() -> None:
    with patch.dict(os.environ, {"TENANT_TENANT_B_DB_URL": "sqlite:///unused"}):
        response = _tenant_call({"X-Tenant-ID": "tenant-b"})

    assert response.status_code == 400


def test_tenant_header_cannot_override_token_claim() -> None:
    env = {"TENANT_TRUST_GATEWAY_HEADER": "true", "TENANT_TENANT_B_DB_URL": "sqlite:///unused"}
    with patch.dict(os.environ, env):
        response = _tenant_call({"Authorization": _bearer("tenant-a"), "X-Tenant-ID": "tenant-b"})

    assert response.status_code == 403
    assert b"tenant-b" not in response.get_body()


@pytest.mark.parametrize("alg", ["none", "None", " none ", "\tNONE\n"])
def test_unsigned_token_variants_are_not_accepted(alg: str) -> None:
    response = _tenant_call({"Authorization": _bearer("tenant-a", alg=alg)})

    assert response.status_code == 400


def test_unsigned_token_is_not_accepted_as_tenant_context() -> None:
    response = _tenant_call({"Authorization": _bearer("tenant-a", alg="none")})

    assert response.status_code == 400


def test_unmapped_tenant_error_does_not_echo_input_or_setting_name() -> None:
    response = _tenant_call({"Authorization": _bearer("unmapped-tenant")})

    assert response.status_code == 404
    body = response.get_body().decode()
    assert "unmapped" not in body.lower()
    assert "TENANT_" not in body


@pytest.mark.parametrize(
    "tenant",
    ["tenant_a", "tenant a", "../x", "a" * 80, "TENANT-A", " tenant-a", "tenant-a ", "tenant-a\t"],
)
def test_malformed_tenant_ids_are_rejected(tenant: str) -> None:
    with patch.dict(os.environ, {"TENANT_TENANT_A_DB_URL": "sqlite:///unused"}):
        response = _tenant_call({"Authorization": _bearer(tenant)})

    assert response.status_code == 400


def _websocket_module() -> ModuleType:
    return load_example_module(WEBSOCKET_EXAMPLE)


def _handler(module: ModuleType, name: str) -> Callable[..., func.HttpResponse]:
    return cast(Callable[..., func.HttpResponse], getattr(module, name).build().get_user_function())


def test_negotiate_rejects_caller_chosen_user_id() -> None:
    module = _websocket_module()
    client = MagicMock()
    with patch.object(module, "_build_webpubsub_client", return_value=client):
        response = _handler(module, "negotiate")(
            req=_request(headers={"x-user-id": "admin"}), context=CONTEXT
        )

    assert response.status_code == 401
    client.get_client_access_token.assert_not_called()


def test_negotiate_uses_the_authenticated_principal() -> None:
    module = _websocket_module()
    client = MagicMock()
    client.get_client_access_token.return_value = {"url": "wss://x"}
    with patch.object(module, "_build_webpubsub_client", return_value=client):
        response = _handler(module, "negotiate")(
            req=_request(headers={"x-ms-client-principal-id": "user-1", "x-user-id": "admin"}),
            context=CONTEXT,
        )

    assert response.status_code == 200
    assert client.get_client_access_token.call_args.kwargs["user_id"] == "user-1"


def test_publish_requires_authentication_and_matching_user() -> None:
    module = _websocket_module()
    client = MagicMock()
    payload = json.dumps({"user_id": "admin", "room": "r", "message": "m"}).encode()
    handler = _handler(module, "publish")
    with patch.object(module, "_build_webpubsub_client", return_value=client):
        anonymous = handler(req=_request(body=payload), context=CONTEXT)
        spoofed = handler(
            req=_request(headers={"x-ms-client-principal-id": "user-1"}, body=payload),
            context=CONTEXT,
        )

    assert anonymous.status_code == 401
    assert spoofed.status_code == 403
    client.send_to_group.assert_not_called()


def test_publish_does_not_log_the_message_body() -> None:
    module = _websocket_module()
    payload = json.dumps({"user_id": "user-1", "room": "r", "message": "private text"}).encode()
    with (
        patch.object(module, "_build_webpubsub_client", return_value=MagicMock()),
        patch.object(module, "logger") as logger,
    ):
        response = _handler(module, "publish")(
            req=_request(headers={"x-ms-client-principal-id": "user-1"}, body=payload),
            context=CONTEXT,
        )

    assert response.status_code == 200
    assert "private text" not in repr(logger.info.call_args_list)


def test_events_options_only_allows_the_configured_service_origin() -> None:
    module = _websocket_module()
    handler = _handler(module, "handle_event")
    with patch.dict(os.environ, {"WebPubSubConnectionString": CONNECTION_STRING}):
        foreign = handler(
            req=_request("OPTIONS", {"WebHook-Request-Origin": "evil.example"}), context=CONTEXT
        )
        service = handler(
            req=_request("OPTIONS", {"WebHook-Request-Origin": "demo.webpubsub.azure.com"}),
            context=CONTEXT,
        )

    assert foreign.status_code == 403
    assert service.status_code == 204
    assert service.headers["WebHook-Allowed-Origin"] == "demo.webpubsub.azure.com"


def test_events_post_requires_a_valid_signature() -> None:
    module = _websocket_module()
    handler = _handler(module, "handle_event")
    signature = hmac.new(ACCESS_KEY.encode(), b"conn-1", hashlib.sha256).hexdigest()
    with patch.dict(os.environ, {"WebPubSubConnectionString": CONNECTION_STRING}):
        unsigned = handler(req=_request(headers={"ce-connectionid": "conn-1"}), context=CONTEXT)
        forged = handler(
            req=_request(headers={"ce-connectionid": "conn-1", "ce-signature": "sha256=00"}),
            context=CONTEXT,
        )
        signed = handler(
            req=_request(
                headers={
                    "ce-connectionid": "conn-1",
                    "ce-signature": f"sha256={signature}",
                    "ce-type": "azure.webpubsub.user.message",
                }
            ),
            context=CONTEXT,
        )

    assert unsigned.status_code == 401
    assert forged.status_code == 401
    assert signed.status_code == 200


@pytest.mark.parametrize(
    ("value", "loaded", "unresolved", "status"),
    [
        ("@Microsoft.KeyVault(SecretUri=https://v.vault.azure.net/secrets/s/)", False, True, 503),
        ("@microsoft.keyvault(VaultName=v;SecretName=s)", False, True, 503),
        ("", False, False, 503),
        (" ", False, False, 503),
        ("\t\n", False, False, 503),
        ("  @Microsoft.KeyVault(VaultName=v;SecretName=s)  ", False, True, 503),
        ("a-real-secret-value", True, False, 200),
    ],
)
def test_keyvault_reference_is_not_reported_as_loaded(
    value: str, loaded: bool, unresolved: bool, status: int
) -> None:
    module = load_example_module(KEYVAULT_EXAMPLE)
    handler = module.secretless_keyvault
    with patch.dict(os.environ, {"UPSTREAM_API_KEY": value}):
        response = handler(SimpleNamespace(method="GET"))

    payload = json.loads(response.get_body())
    assert payload["secretLoaded"] is loaded
    assert payload["referenceUnresolved"] is unresolved
    assert response.status_code == status
    assert not value.strip() or value.strip().encode() not in response.get_body()
