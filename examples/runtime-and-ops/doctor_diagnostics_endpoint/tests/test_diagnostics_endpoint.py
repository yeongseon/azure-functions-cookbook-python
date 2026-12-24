from __future__ import annotations

import json
from typing import Any

import azure.functions as func
import pytest

from app.functions import diagnostics as diagnostics_module


def _make_request(url: str = "http://localhost/api/health") -> func.HttpRequest:
    return func.HttpRequest(method="GET", url=url, body=None)


def test_get_health_returns_healthy_json() -> None:
    response = diagnostics_module.get_health(_make_request())
    assert response.status_code == 200
    assert response.mimetype == "application/json"
    assert json.loads(response.get_body()) == {"status": "healthy"}


@pytest.mark.parametrize(
    "handler", [diagnostics_module.get_diagnostics, diagnostics_module.get_diagnostics_summary]
)
@pytest.mark.parametrize("target", ["missing", __file__])
def test_invalid_scan_target_is_a_configuration_error(
    handler: Any, target: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("AFD_TARGET_PATH", target)
    response = handler(_make_request())
    assert response.status_code == 500
    error = json.loads(response.get_body())["error"]
    assert "AFD_TARGET_PATH" in error
    assert target not in error
