# Queue-Backed Job

📖 [Full documentation](https://yeongseon.dev/azure-functions-python/cookbook/patterns/async-apis-and-jobs/queue-backed-job/)

HTTP + Storage Queue recipe for accepting a job, returning `202 Accepted`, and polling a stored status record.

## Prerequisites

- Python 3.11+
- [Azure Functions Core Tools v4](https://learn.microsoft.com/azure/azure-functions/functions-run-local)
- [Azurite](https://learn.microsoft.com/azure/storage/common/storage-use-azurite) or an Azure Storage account

The queue (`job-requests`) and the blob container (`job-status`) are created on first use.

## What It Demonstrates

- HTTP POST endpoint at `/api/jobs`
- Input validation, OpenAPI metadata, and structured logging on the submission API
- Queue output binding for background job dispatch
- Queue-triggered worker for asynchronous processing
- HTTP GET polling endpoint at `/api/jobs/{job_id}` backed by blob-stored job status

## Run Locally

```bash
cd examples/async-apis-and-jobs/queue_backed_job
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp local.settings.json.example local.settings.json
func start
```

## Example Request

```bash
curl -X POST "http://localhost:7071/api/jobs" \
  -H "Content-Type: application/json" \
  -d '{"job_type":"thumbnail","customer_id":"cust-123","payload":{"asset_url":"https://example.invalid/image.png"}}'
```

The response includes `job_id` and `status_url`. Poll that URL until the job reaches `completed`.

```bash
curl "http://localhost:7071/api/jobs/<job-id>"
```

## Limits

A message can hold 48 KiB of JSON (64 KiB after the base64 encoding the output binding applies).
The host indents the JSON before storing it, and that indentation counts. Larger requests get `413`
and nothing is queued; put large data in Blob Storage and queue a reference to it.

The worker writes `running` and `completed`. It does not record a failure: a message that keeps
failing moves to `job-requests-poison` and its job keeps the last written status. A job can also stay
`accepted` if Storage rejects the queue message for another reason, because the host sends it after
the function returns.
