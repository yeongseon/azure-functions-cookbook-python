from __future__ import annotations

import io
import json
import logging
from pathlib import Path
from typing import Any
import warnings

import azure.functions as func
import pytest

from tests._isolation import load_example_module

EXAMPLE = "apis-and-ingress/full_stack_crud_api"


def _handlers(module: Any) -> dict[str, Any]:
    return {f.get_function_name(): f.get_user_function() for f in module.app.get_functions()}


def _request(method: str, url: str, *, body: dict[str, Any] | None = None, **params: str) -> Any:
    return func.HttpRequest(
        method=method,
        url=url,
        body=json.dumps(body).encode() if body is not None else b"",
        headers={"Content-Type": "application/json"},
        route_params=params,
    )


def test_module_import_registers_functions_without_reachable_database(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    # Given: DB_URL points into a directory that does not exist, so no connection can succeed
    missing = tmp_path / "no-such-dir" / "items.db"
    monkeypatch.setenv("DB_URL", f"sqlite:///{missing}")

    # When: the module is imported
    module = load_example_module(EXAMPLE)

    # Then: every function is indexed and no database file or directory was touched
    assert {"openapi_json", "list_items", "get_item", "create_item"} <= set(_handlers(module))
    assert not missing.parent.exists()


def test_request_without_reachable_database_fails_at_use_not_import(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    # Given: an unreachable database and an already imported module
    monkeypatch.setenv("DB_URL", f"sqlite:///{tmp_path / 'no-such-dir' / 'items.db'}")
    module = load_example_module(EXAMPLE)

    # When / Then: the first query fails, because storage is only touched on use
    with pytest.raises(Exception, match="unable to open database file"):
        module.SessionLocal().close()


def test_explicit_init_then_crud_round_trip(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    # Given: a temporary database initialised through the explicit schema step
    monkeypatch.setenv("DB_URL", f"sqlite:///{tmp_path / 'items.db'}")
    module = load_example_module(EXAMPLE)
    module.init_schema()
    handlers = _handlers(module)
    payload = {"name": "Widget", "description": "Starter", "price": 9.99}

    # When: an item is created and listed
    created = handlers["create_item"](_request("POST", "http://x/api/items", body=payload))
    listed = handlers["list_items"](_request("GET", "http://x/api/items"))

    # Then: the item round-trips through the database
    assert created.status_code == 201
    assert json.loads(listed.get_body())["total"] == 1


def test_sqlite_quickstart_creates_schema_on_first_use(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    # Given: a fresh SQLite file and no explicit init call
    monkeypatch.setenv("DB_URL", f"sqlite:///{tmp_path / 'fresh.db'}")
    handlers = _handlers(load_example_module(EXAMPLE))

    # When: the first request lists items
    listed = handlers["list_items"](_request("GET", "http://x/api/items"))

    # Then: the table was created on demand and the collection is empty
    assert listed.status_code == 200
    assert json.loads(listed.get_body())["total"] == 0


def test_non_sqlite_database_is_never_created_implicitly(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    # Given: a non-SQLite URL (no driver is needed because nothing connects)
    monkeypatch.setenv("DB_URL", "postgresql+psycopg://u:p@127.0.0.1:1/db")
    module = load_example_module(EXAMPLE)

    # When / Then: first-use schema creation is a no-op, so the deployment owns schema setup
    module._ensure_schema()
    assert module._schema_ready == set()


def test_oversized_page_is_rejected_instead_of_overflowing_the_database(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    # Given: an initialised SQLite database
    monkeypatch.setenv("DB_URL", f"sqlite:///{tmp_path / 'items.db'}")
    handlers = _handlers(load_example_module(EXAMPLE))

    # When: the page number is far beyond anything the offset can hold
    response = handlers["list_items"](
        func.HttpRequest(
            method="GET",
            url="http://x/api/items?page=99999999999999999999",
            params={"page": "99999999999999999999"},
            body=b"",
            headers={},
        )
    )

    # Then: the structured validation error is returned instead of a 500
    assert response.status_code == 422


@pytest.mark.parametrize("price", [1e20, 100_000_000, 1.005, -1])
def test_price_outside_numeric_10_2_is_rejected(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, price: float
) -> None:
    # Given: an initialised SQLite database
    monkeypatch.setenv("DB_URL", f"sqlite:///{tmp_path / 'items.db'}")
    handlers = _handlers(load_example_module(EXAMPLE))

    # When: a price that does not fit Numeric(10, 2) is submitted
    response = handlers["create_item"](
        _request(
            "POST", "http://x/api/items", body={"name": "x", "description": "d", "price": price}
        )
    )

    # Then: it is rejected and nothing was stored
    assert response.status_code == 422
    listed = handlers["list_items"](_request("GET", "http://x/api/items"))
    assert json.loads(listed.get_body())["total"] == 0


def test_price_at_the_numeric_10_2_limit_is_stored_exactly(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setenv("DB_URL", f"sqlite:///{tmp_path / 'items.db'}")
    handlers = _handlers(load_example_module(EXAMPLE))

    response = handlers["create_item"](
        _request(
            "POST",
            "http://x/api/items",
            body={"name": "x", "description": "d", "price": 99_999_999.99},
        )
    )

    assert response.status_code == 201
    assert json.loads(response.get_body())["price"] == 99_999_999.99


def test_structured_fields_reach_the_host_log_handler(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    # Given: the Functions environment, with a root handler standing in for the host's handler
    monkeypatch.setenv("FUNCTIONS_WORKER_RUNTIME", "python")
    monkeypatch.setenv("DB_URL", f"sqlite:///{tmp_path / 'items.db'}")
    stream = io.StringIO()
    host_handler = logging.StreamHandler(stream)
    root = logging.getLogger()
    monkeypatch.setattr(root, "level", logging.INFO)
    root.addHandler(host_handler)
    try:
        with warnings.catch_warnings():
            # setup_logging(format="json") alone warns that format is ignored under the host
            warnings.filterwarnings("error", message=".*'format' parameter is ignored")
            handlers = _handlers(load_example_module(EXAMPLE))

        # When: an item is created
        payload = {"name": "Widget", "description": "Starter", "price": 9.99}
        handlers["create_item"](_request("POST", "http://x/api/items", body=payload))
    finally:
        root.removeHandler(host_handler)

    # Then: the host handler wrote a JSON line that carries the structured fields
    record = json.loads(stream.getvalue().strip().splitlines()[-1])
    assert record["message"] == "Created item."
    assert record["extra"]["operation"] == "create_item"
    assert record["extra"]["item_id"] == 1
