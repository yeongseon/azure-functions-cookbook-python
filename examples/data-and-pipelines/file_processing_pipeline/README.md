# File Processing Pipeline

📖 [Full documentation](https://yeongseon.dev/azure-functions-python/cookbook/patterns/data-and-pipelines/file-processing-pipeline/)

Blob-triggered Azure Function that validates uploaded CSV or JSON files, transforms the records, and persists the processed result to a database.

## Prerequisites

- Python 3.11+
- [Azure Functions Core Tools v4](https://learn.microsoft.com/azure/azure-functions/functions-run-local)
- [Azurite](https://learn.microsoft.com/azure/storage/common/storage-use-azurite) for local blob storage
- A database reachable through the `DB_URL` consumed by `azure-functions-db-python`

## Environment Variables

| Variable | Purpose | Example |
|----------|---------|---------|
| `AzureWebJobsStorage` | Storage account for the blob trigger | `UseDevelopmentStorage=true` |
| `DB_URL` | Target database for processed file records | `postgresql+psycopg://postgres:postgres@localhost:5432/appdb` |

Copy `local.settings.json.example` to `local.settings.json` and fill in the values.

## What It Demonstrates

- `@app.blob_trigger(..., source=func.BlobSource.EVENT_GRID)` for Event Grid-backed blob activation
- Validation for required `id`, `category`, and `amount` fields in CSV and JSON payloads
- Record normalization plus summary generation before persistence
- Structured logging with `azure-functions-logging-python`
- Database output binding with `azure-functions-db-python`

## PostgreSQL setup

The example settings use the Psycopg 3 dialect (`postgresql+psycopg://`).
After activating the recipe virtual environment, install the PostgreSQL extra
only if you use PostgreSQL:

```bash
pip install "azure-functions-db[postgres]>=0.8.1"
```

Create an empty PostgreSQL database (the sample uses `appdb`) and update
`DB_URL` with your local connection settings. Run this once in the target
database using `psql` or your SQL client, before starting the app:

```sql
CREATE TABLE IF NOT EXISTS processed_files (
    id TEXT PRIMARY KEY,
    blob_name TEXT NOT NULL,
    source_format TEXT NOT NULL,
    record_count INTEGER NOT NULL,
    total_amount DOUBLE PRECISION NOT NULL,
    processed_at TEXT NOT NULL,
    items JSONB NOT NULL
);
```

The output binding reflects an existing table; it does not create one. The
`items` column stores the normalized array as JSON, and `processed_at` stores
the recipe's UTC ISO 8601 string. Use a role that can see and insert into this
table. `IF NOT EXISTS` does not migrate an existing table. For another database,
use its own driver and equivalent column types instead of the PostgreSQL extra.

## Run Locally

```bash
cd examples/data-and-pipelines/file_processing_pipeline
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp local.settings.json.example local.settings.json
```

Install the driver and create the destination table as described above, then
start the host:

```bash
func start
```

Then follow [Trigger it locally](#trigger-it-locally).

Example CSV:

```text
id,category,amount
order-1001,Retail,19.95
order-1002,Wholesale,40.00
```

Example JSON:

```json
[
  {"id": "order-1001", "category": "Retail", "amount": 19.95},
  {"id": "order-1002", "category": "Wholesale", "amount": 40.0}
]
```

## Trigger it locally

This trigger uses `source=EventGrid`, so it does not poll: uploading a file to Azurite alone does
not run the function. With Azurite and the host running, upload a blob:

```bash
pip install azure-storage-blob
python -c "from azure.storage.blob import BlobServiceClient; c = BlobServiceClient.from_connection_string('UseDevelopmentStorage=true').get_container_client('incoming'); c.exists() or c.create_container(); c.upload_blob('orders.csv', b'id,category,amount\\norder-1001,Retail,19.95\\n', overwrite=True)"
```

Then deliver the event the way Event Grid would. The extension needs `url`, `eTag` and `blobType`;
use a new `eTag` value to replay the same blob:

```bash
curl -X POST "http://localhost:7071/runtime/webhooks/blobs?functionName=Host.Functions.process_uploaded_file" \
  -H "Content-Type: application/json" \
  -H "aeg-event-type: Notification" \
  -d '[{"id":"1","topic":"local","subject":"/blobServices/default/containers/incoming/blobs/orders.csv","eventType":"Microsoft.Storage.BlobCreated","eventTime":"2026-01-01T00:00:00Z","data":{"url":"http://127.0.0.1:10000/devstoreaccount1/incoming/orders.csv","eTag":"local-1","blobType":"BlockBlob"},"dataVersion":"1","metadataVersion":"1"}]'
```

The host answers `202 Accepted` and then runs the function.

## Expected Output

- Logs show the start, validation, transformation, and persistence stages.
- The `processed_files` table holds one record per blob name. Blob events can be delivered more than
  once, so the row id is derived from the blob name and the write is an upsert. Uploading new content
  under the same name replaces the row; use unique names if you need a history. Rows written by
  earlier versions of this recipe have random ids and are not replaced.
- Amounts and the derived total must be finite. If an amount or the total is invalid, the file is rejected before the database output is set.
- Invalid files raise validation errors and are retried according to Azure Functions behavior.
