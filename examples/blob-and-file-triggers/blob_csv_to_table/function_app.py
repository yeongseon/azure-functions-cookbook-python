from __future__ import annotations

import csv
import io
import os
from urllib.parse import quote, unquote, urlparse

import azure.functions as func
from azure_functions_logging import JsonFormatter, get_logger, setup_logging, with_context

setup_logging(format="json", functions_formatter=JsonFormatter())
logger = get_logger(__name__)
app = func.FunctionApp()

# Columns Table Storage (or this recipe) owns; CSV columns with these names are ignored.
RESERVED_COLUMNS = ("PartitionKey", "RowKey", "Timestamp")


def _blob_parts(blob_url: str) -> tuple[str, str]:
    parsed = urlparse(blob_url)
    parts = parsed.path.lstrip("/").split("/", 1)
    if len(parts) != 2:
        raise ValueError(f"Unexpected blob URL: {blob_url}")
    # The URL path is percent-encoded (Event Grid delivers the blob's
    # logical name URL-encoded); BlobClient.from_connection_string encodes
    # its blob_name argument itself, so passing the raw encoded segment
    # through unchanged would encode it a second time. unquote (not a
    # form-style plus-to-space decode) recovers the original logical name.
    return parts[0], unquote(parts[1])


def _read_rows(data: bytes, blob_name: str) -> list[dict[str, str]]:
    """Parse the whole CSV before writing, so a bad file leaves no partial rows."""
    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError as error:
        raise ValueError(f"CSV blob '{blob_name}' is not UTF-8 encoded.") from error
    rows = list(csv.DictReader(io.StringIO(text)))
    for number, row in enumerate(rows, start=1):
        if None in row:
            raise ValueError(f"CSV blob '{blob_name}' row {number} has more cells than the header.")
    return rows


@app.function_name(name="blob_csv_to_table")
@app.event_grid_trigger(arg_name="event")
@with_context
def blob_csv_to_table(event: func.EventGridEvent, context: func.Context) -> None:
    data = event.get_json()
    container, blob_name = _blob_parts(str(data["url"]))

    from azure.data.tables import TableServiceClient
    from azure.storage.blob import BlobClient

    connection = os.environ["AzureWebJobsStorage"]
    table_name = os.getenv("CSV_TABLE_NAME", "CsvRows")
    blob_client = BlobClient.from_connection_string(
        connection, container_name=container, blob_name=blob_name
    )
    table_client = TableServiceClient.from_connection_string(connection).get_table_client(
        table_name
    )
    rows = _read_rows(blob_client.download_blob().readall(), blob_name)

    processed = 0
    for index, row in enumerate(rows, start=1):
        # Table Storage forbids '/', '\\', '#', '?' in PartitionKey. Percent-
        # encoding (not a naive '/' -> '-' replace) is injective: distinct
        # blob names -- e.g. 'reports/2026.csv' and 'reports-2026.csv' --
        # can no longer collide on the same PartitionKey and silently
        # overwrite each other's rows (#373).
        columns = {key: value for key, value in row.items() if key not in RESERVED_COLUMNS}
        entity = {**columns, "PartitionKey": quote(blob_name, safe=""), "RowKey": str(index)}
        table_client.upsert_entity(entity=entity)
        processed += 1

    logger.info(
        "Loaded CSV blob into Table Storage",
        extra={"blob_name": blob_name, "table_name": table_name, "processed": processed},
    )
