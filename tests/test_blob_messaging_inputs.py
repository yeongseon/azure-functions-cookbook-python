"""Regression tests for #618: blob, stream and messaging input handling."""

from __future__ import annotations

from types import SimpleNamespace
from typing import Any

import pytest

from tests._isolation import load_example_module


def test_csv_accepts_bom_and_rejects_bad_files() -> None:
    module = load_example_module("blob-and-file-triggers/blob_csv_to_table")

    assert module._read_rows(b"\xef\xbb\xbfid,x\n1,2\n", "a.csv") == [{"id": "1", "x": "2"}]
    with pytest.raises(ValueError, match="not UTF-8"):
        module._read_rows(b"id\n\xe9\n", "a.csv")
    with pytest.raises(ValueError, match="row 1 has more cells"):
        module._read_rows(b"id\n1,2\n", "a.csv")


@pytest.mark.parametrize("value", ["nan", "inf", "-inf"])
def test_batch_window_ignores_non_finite_values(value: str) -> None:
    module = load_example_module("streams-and-telemetry/eventhub_batch_window")
    event: Any = SimpleNamespace(
        get_body=lambda: f'{{"metric": "m", "value": "{value}"}}'.encode(), partition_key=None
    )

    assert module.aggregate_batch([event])["total_value"] == 0.0


@pytest.mark.parametrize("body", [b'{"items": null}', b'{"items": 5}', b'{"items": ["x"]}'])
def test_inventory_handler_tolerates_bad_items(body: bytes) -> None:
    module = load_example_module("messaging-and-pubsub/servicebus_topic_fanout")
    message = SimpleNamespace(get_body=lambda: body, delivery_count=1)

    module.order_inventory_handler.build().get_user_function()(message)
