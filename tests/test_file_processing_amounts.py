"""Data validity checks for the file processing pipeline (#625)."""

from __future__ import annotations

import inspect
import json
from unittest.mock import Mock

import pytest

from tests._isolation import load_example_module


def _process(blob_name: str, payload: bytes, out: Mock) -> None:
    module = load_example_module("data-and-pipelines/file_processing_pipeline")
    binding = next(
        function
        for function in module.app.get_functions()
        if function.get_function_name() == "process_uploaded_file"
    )
    blob = Mock(name="blob")
    blob.name = blob_name
    blob.read.return_value = payload

    # Run the actual recipe code, but not the DB binding wrapper or a real DB.
    inspect.unwrap(binding.get_user_function())(myblob=blob, out=out)


@pytest.mark.parametrize(
    ("name", "payload", "source_format"),
    [
        (
            "input.csv",
            b"id,category,amount\na,Retail,12.34\nb,Wholesale,-2.00\n",
            "csv",
        ),
        (
            "input.json",
            b'[{"id":"a","category":"Retail","amount":12.34},'
            b'{"id":"b","category":"Wholesale","amount":"-2.00"}]',
            "json",
        ),
    ],
)
def test_finite_amounts_keep_existing_output(name: str, payload: bytes, source_format: str) -> None:
    out = Mock()
    _process(name, payload, out)
    out.set.assert_called_once()
    record = out.set.call_args.args[0]
    assert record["source_format"] == source_format
    assert record["record_count"] == 2
    assert record["total_amount"] == 10.34
    assert [item["category"] for item in record["items"]] == ["retail", "wholesale"]
    assert [item["amount"] for item in record["items"]] == [12.34, -2.0]
    json.dumps(record, allow_nan=False)


@pytest.mark.parametrize("amount", ["NaN", "Infinity", "-Infinity", "1e999"])
@pytest.mark.parametrize("source_format", ["csv", "json"])
def test_nonfinite_amount_rejects_whole_file(amount: str, source_format: str) -> None:
    if source_format == "csv":
        payload = f"id,category,amount\na,Retail,12.34\nb,Wholesale,{amount}\n".encode()
    else:
        payload = (
            '[{"id":"a","category":"Retail","amount":12.34},'
            f'{{"id":"b","category":"Wholesale","amount":{amount}}}]'
        ).encode()
    out = Mock()
    with pytest.raises(ValueError, match=r"Validation failed for rows \[2\]"):
        _process(f"input.{source_format}", payload, out)
    out.set.assert_not_called()


def test_json_integer_too_large_for_float_rejects_row() -> None:
    payload = json.dumps([{"id": "a", "category": "Retail", "amount": 10**400}]).encode()
    out = Mock()
    with pytest.raises(ValueError, match=r"Validation failed for rows \[1\]"):
        _process("input.json", payload, out)
    out.set.assert_not_called()


def test_finite_amounts_with_nonfinite_total_reject_whole_file() -> None:
    payload = b"id,category,amount\na,Retail,1.7e308\nb,Wholesale,1.7e308\n"
    out = Mock()
    with pytest.raises(ValueError, match="total amount must be finite"):
        _process("input.csv", payload, out)
    out.set.assert_not_called()
