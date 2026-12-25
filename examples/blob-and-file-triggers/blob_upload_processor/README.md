# Blob Upload Processor

📖 [Full documentation](https://yeongseon.dev/azure-functions-python/cookbook/patterns/blob-and-file-triggers/blob-upload-processor/)

Blob-triggered Azure Function that processes uploaded files from `uploads/{name}`.

## Prerequisites

- Python 3.11+
- [Azure Functions Core Tools v4](https://learn.microsoft.com/azure/azure-functions/functions-run-local)
- [Azurite](https://learn.microsoft.com/azure/storage/common/storage-use-azurite) (local Storage emulator)

## What It Demonstrates

- Blob trigger in storage polling mode
- Logging blob name, size, and metadata
- Handling edge cases for empty blobs and large blob warnings

## Run Locally

```bash
cd examples/blob-and-file-triggers/blob_upload_processor
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp local.settings.json.example local.settings.json
func start
```

## Create the storage resources

The function does not create these. With Azurite running, and after installing the recipe, run once:

```bash
python -c "from azure.storage.blob import BlobServiceClient; s = BlobServiceClient.from_connection_string('UseDevelopmentStorage=true'); s.create_container('uploads')"
```

## Run the tests

```bash
python -m pytest tests
```

## Expected Output

- Uploading a blob to `uploads/` triggers processing logs.
- Empty blobs are skipped with a warning, and large blobs log a size warning.
