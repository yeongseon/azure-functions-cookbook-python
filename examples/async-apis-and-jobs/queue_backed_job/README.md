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
- Sending to the queue with the Storage SDK, so that a failed send is reported to the caller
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

## Expected Output

Recorded with `func start` on a local host. With Azurite, `POST /api/jobs` returns `202`:

```json
{"status": "accepted", "job_id": "<job-id>", "status_url": "http://localhost:7071/api/jobs/<job-id>", "queue": "job-requests"}
```

A few seconds later the status URL returns `200` with `"status": "completed"` and a `result` object
holding `artifactUrl` and `summary`.

## Limits

A message can hold 48 KiB of JSON (64 KiB after base64 encoding). Larger requests get `413` and
nothing is queued; put large data in Blob Storage and queue a reference to it.

## Failures

An output binding would send the message after the function returns, too late to tell the caller
about a failure. The function therefore sends it itself, and records the job as `accepted` only
after Storage confirms the message:

- **The send fails:** nothing is recorded and the caller gets `503` with `job_id` and `status_url`.
  A lost response can mean that the message did arrive. The worker then records the job under that
  URL, so check it before submitting again; `404` means not queued or not started yet.
- **The send succeeds but the record cannot be written:** the caller still gets `202`. The URL
  returns `404` until the worker writes the job.

A message can be delivered more than once (the SDK retries a send, and queue delivery is
at-least-once), and a resubmitted request is a new job. Make real workers idempotent.

The worker writes `running` and `completed`. It does not record a failure: a message that keeps
failing moves to `job-requests-poison` and its job keeps the last written status, if any.
