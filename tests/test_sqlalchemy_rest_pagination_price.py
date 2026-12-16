from __future__ import annotations

from collections.abc import Iterator
import json
from pathlib import Path
import sys
from typing import Any

import azure.functions as func
import pytest

from tests._isolation import load_example_module

EXAMPLE = "data-and-pipelines/sqlalchemy_rest_pagination"


@pytest.fixture(autouse=True)
def _own_models_module(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    # Several recipes ship a top-level ``models`` module; do not reuse another recipe's.
    monkeypatch.delitem(sys.modules, "models", raising=False)
    yield
    sys.modules.pop("models", None)


def _handlers(module: Any) -> dict[str, Any]:
    return {f.get_function_name(): f.get_user_function() for f in module.app.get_functions()}


def _create(handlers: dict[str, Any], price: float) -> Any:
    return handlers["create_item"](
        func.HttpRequest(
            method="POST",
            url="http://x/api/items",
            body=json.dumps({"name": "x", "price": price}).encode(),
            headers={"Content-Type": "application/json"},
        )
    )


@pytest.mark.parametrize("price", [1e20, 100_000_000, 1.005, -1, float("nan"), float("inf")])
def test_price_outside_numeric_10_2_is_rejected(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, price: float
) -> None:
    # Given: an initialised SQLite database
    monkeypatch.setenv("DB_URL", f"sqlite:///{tmp_path / 'items.db'}")
    handlers = _handlers(load_example_module(EXAMPLE))

    # When: a price that does not fit Numeric(10, 2) is submitted
    response = _create(handlers, price)

    # Then: it is rejected and nothing was stored
    assert response.status_code == 422
    listed = handlers["list_items"](
        func.HttpRequest(method="GET", url="http://x/api/items", body=b"", headers={})
    )
    assert json.loads(listed.get_body())["total"] == 0


def test_oversized_page_is_rejected_instead_of_overflowing_the_database(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setenv("DB_URL", f"sqlite:///{tmp_path / 'items.db'}")
    handlers = _handlers(load_example_module(EXAMPLE))

    response = handlers["list_items"](
        func.HttpRequest(
            method="GET",
            url="http://x/api/items?page=99999999999999999999",
            params={"page": "99999999999999999999"},
            body=b"",
            headers={},
        )
    )

    assert response.status_code == 422


def test_price_at_the_numeric_10_2_limit_is_stored_exactly(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setenv("DB_URL", f"sqlite:///{tmp_path / 'items.db'}")
    handlers = _handlers(load_example_module(EXAMPLE))

    response = _create(handlers, 99_999_999.99)

    assert response.status_code == 201
    assert json.loads(response.get_body())["price"] == 99_999_999.99
