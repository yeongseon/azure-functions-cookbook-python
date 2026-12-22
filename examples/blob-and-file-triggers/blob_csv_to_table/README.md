# Blob CSV to Table

📖 [Full documentation](https://yeongseon.dev/azure-functions-python/cookbook/patterns/blob-and-file-triggers/blob-csv-to-table/)

Event Grid-driven ingestion pattern that reads uploaded CSV blobs and writes normalized rows into Azure Table Storage.

## Prerequisites

- Python 3.11+
- Azure Functions Core Tools v4
- Azurite or Azure Storage account with blob and table endpoints

## Run Locally

```bash
cd examples/blob-and-file-triggers/blob_csv_to_table
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp local.settings.json.example local.settings.json
func start
```

## Input Rules

- The file must be UTF-8 (a byte order mark is accepted).
- Columns named `PartitionKey`, `RowKey` or `Timestamp` are ignored.
- A file that is not UTF-8, or has a row with more cells than the header, fails
  before any row is written.
- With duplicate header names, the last value wins.

## Expected Output

- New CSV uploads emit Event Grid notifications.
- Each parsed CSV row is upserted into the configured table.
