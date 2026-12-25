# Blob Thumbnail Generator

📖 [Full documentation](https://yeongseon.dev/azure-functions-python/cookbook/patterns/blob-and-file-triggers/blob-thumbnail-generator/)

Event Grid-driven blob processor that generates thumbnails and writes them to a separate output container.

## Prerequisites

- Python 3.11+
- Azure Functions Core Tools v4
- Azurite or Azure Storage account with blob containers

## Run Locally

```bash
cd examples/blob-and-file-triggers/blob_thumbnail_generator
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp local.settings.json.example local.settings.json
func start
```

## Limitations

- An animated image becomes a single still frame.
- The color mode is kept, so a CMYK JPEG stays CMYK.

## Create the storage resources

The function does not create these. With Azurite running, and after installing the recipe, run once:

```bash
python -c "from azure.storage.blob import BlobServiceClient; s = BlobServiceClient.from_connection_string('UseDevelopmentStorage=true'); s.create_container('images'); s.create_container('thumbnails')"
```

To simulate the event locally, upload `photo.png` to the `images` container, then post a
`BlobCreated` event. The function reads only the path of `url`, so keep the host name as shown:

```bash
curl -X POST "http://localhost:7071/runtime/webhooks/EventGrid?functionName=blob_thumbnail_generator" \
  -H "Content-Type: application/json" \
  -H "aeg-event-type: Notification" \
  -d '[{"id":"1","topic":"local","subject":"/blobServices/default/containers/images/blobs/photo.png","eventType":"Microsoft.Storage.BlobCreated","eventTime":"2026-01-01T00:00:00Z","data":{"url":"https://devstoreaccount1.blob.core.windows.net/images/photo.png"},"dataVersion":"1","metadataVersion":"1"}]'
```

## Expected Output

- Blob-created Event Grid notifications invoke the function.
- The function writes a resized image to the `thumbnails` container.
