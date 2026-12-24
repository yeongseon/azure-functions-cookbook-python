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

## Create the storage resources

The function does not create these. With Azurite running, and after installing the recipe, run once:

```bash
python -c "from azure.storage.blob import BlobServiceClient; s = BlobServiceClient.from_connection_string('UseDevelopmentStorage=true'); s.create_container('csv')"
python -c "from azure.data.tables import TableServiceClient; TableServiceClient.from_connection_string('UseDevelopmentStorage=true').create_table('CsvRows')"
```

To simulate the event locally, upload `people.csv` to the `csv` container, then post a
`BlobCreated` event. The function reads only the path of `url`, so keep the host name as shown:

```bash
curl -X POST "http://localhost:7071/runtime/webhooks/EventGrid?functionName=blob_csv_to_table" \
  -H "Content-Type: application/json" \
  -H "aeg-event-type: Notification" \
  -d '[{"id":"1","topic":"local","subject":"/blobServices/default/containers/csv/blobs/people.csv","eventType":"Microsoft.Storage.BlobCreated","eventTime":"2026-01-01T00:00:00Z","data":{"url":"https://devstoreaccount1.blob.core.windows.net/csv/people.csv"},"dataVersion":"1","metadataVersion":"1"}]'
```

## Expected Output

- New CSV uploads emit Event Grid notifications.
- Each parsed CSV row is upserted into the configured table.
