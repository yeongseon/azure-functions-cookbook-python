# Claim Check Pattern

📖 [Full documentation](https://yeongseon.dev/azure-functions-python/cookbook/patterns/messaging-and-pubsub/claim-check-pattern/)

Large-message pattern that stores payloads in Blob Storage and passes only a reference through the queue.

## Prerequisites

- Python 3.11+
- Azure Functions Core Tools v4
- Azurite or Azure Storage account with queue and blob support

## Run Locally

```bash
cd examples/messaging-and-pubsub/claim_check_pattern
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp local.settings.json.example local.settings.json
func start
```

## Payload Cleanup

The stored payload blob is not deleted after processing, so the container keeps
growing. Add a storage lifecycle rule, or delete the blob once your processing no
longer needs it for retries or auditing.

## Create the storage resources

The function does not create these. With Azurite running, and after installing the recipe, run once:

```bash
python -c "from azure.storage.blob import BlobServiceClient; s = BlobServiceClient.from_connection_string('UseDevelopmentStorage=true'); s.create_container('claim-check-payloads')"
```

## Expected Output

- `POST /api/claim-check/enqueue` stores the large payload in Blob Storage and queues a claim reference.
- The queue-triggered worker reads the referenced blob and processes the full payload.
