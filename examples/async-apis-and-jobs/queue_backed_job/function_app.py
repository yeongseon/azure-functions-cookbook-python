# pyright: reportMissingImports=false, reportUnknownVariableType=false, reportUnknownMemberType=false, reportUntypedFunctionDecorator=false, reportUnknownParameterType=false, reportAny=false, reportExplicitAny=false, reportUnknownArgumentType=false, reportUntypedBaseClass=false

from __future__ import annotations

import json
import logging
import os
from datetime import UTC, datetime
from typing import Any
from uuid import uuid4

import azure.functions as func
from azure.core.exceptions import AzureError, ResourceExistsError, ResourceNotFoundError
from azure.storage.blob import BlobServiceClient
from azure.storage.queue import QueueClient, TextBase64EncodePolicy
from azure_functions_logging import JsonFormatter, setup_logging
from azure_functions_openapi import openapi
from azure_functions_validation import validate_http
from pydantic import BaseModel, Field

_ = setup_logging(format="json", functions_formatter=JsonFormatter())
logger = logging.getLogger(__name__)

app = func.FunctionApp(http_auth_level=func.AuthLevel.ANONYMOUS)

QUEUE_NAME = os.getenv("JOB_QUEUE_NAME", "job-requests")
STATUS_CONTAINER = os.getenv("JOB_STATUS_CONTAINER", "job-status")


# A Storage Queue message holds 64 KiB of base64 text, which is 48 KiB before encoding.
MAX_QUEUE_MESSAGE_BYTES = 48 * 1024

# The SDK defaults wait 15 seconds or more between retries, too long for an HTTP caller.
STORAGE_OPTIONS: dict[str, Any] = {
    "connection_timeout": 5,
    "read_timeout": 10,
    "retry_total": 1,
    "initial_backoff": 1,
    "increment_base": 2,
}


def serialize_job(message: dict[str, Any]) -> str:
    """Return the queue message text, keeping non-ASCII characters small."""
    text = json.dumps(message, ensure_ascii=False)
    try:
        text.encode("utf-8")
    except UnicodeEncodeError:
        # A lone surrogate cannot be sent as UTF-8, so send it escaped.
        text = json.dumps(message)
    return text


class JobSubmissionRequest(BaseModel):
    job_type: str = Field(..., min_length=1, description="Logical job type")
    customer_id: str = Field(..., min_length=1, description="Customer identifier")
    payload: dict[str, Any] = Field(default_factory=dict, description="Job-specific payload")


def _utc_now() -> str:
    return datetime.now(UTC).isoformat().replace("+00:00", "Z")


def _blob_service_client() -> BlobServiceClient:
    connection_string = os.environ["AzureWebJobsStorage"]
    return BlobServiceClient.from_connection_string(connection_string, **STORAGE_OPTIONS)


def _write_job_status(
    job_id: str, status_payload: dict[str, Any], *, overwrite: bool = True
) -> None:
    blob_client = _blob_service_client().get_blob_client(
        container=STATUS_CONTAINER,
        blob=f"{job_id}.json",
    )
    data = json.dumps(status_payload)
    try:
        blob_client.upload_blob(data, overwrite=overwrite)
    except ResourceNotFoundError:
        # A new storage account has no status container yet.
        try:
            _blob_service_client().create_container(STATUS_CONTAINER)
        except ResourceExistsError:
            pass  # Another request created it first.
        blob_client.upload_blob(data, overwrite=overwrite)


def _read_job_status(job_id: str) -> dict[str, Any] | None:
    blob_client = _blob_service_client().get_blob_client(
        container=STATUS_CONTAINER,
        blob=f"{job_id}.json",
    )
    if not blob_client.exists():
        return None
    return json.loads(blob_client.download_blob().readall())


def _send_job_message(text: str) -> None:
    # Sent from the function, not through an output binding, so that a failure is visible
    # here. The queue trigger expects base64 text.
    queue = QueueClient.from_connection_string(
        os.environ["AzureWebJobsStorage"],
        QUEUE_NAME,
        message_encode_policy=TextBase64EncodePolicy(),
        **STORAGE_OPTIONS,
    )
    try:
        queue.send_message(text)
    except ResourceNotFoundError:
        # A new storage account has no queue yet.
        try:
            queue.create_queue()
        except ResourceExistsError:
            pass  # Another request created it first.
        queue.send_message(text)


def _record_accepted_job(job_id: str, status_payload: dict[str, Any]) -> None:
    # The message is already queued, so this must not replace what the worker may have written,
    # and a failure here must not tell the caller that the job was not queued.
    try:
        _write_job_status(job_id, status_payload, overwrite=False)
    except ResourceExistsError:
        pass  # The worker got there first.
    except AzureError:
        logger.exception("Queued the job but could not record it", extra={"job_id": job_id})


def _json_response(payload: dict[str, Any], status_code: int) -> func.HttpResponse:
    return func.HttpResponse(
        body=json.dumps(payload),
        status_code=status_code,
        mimetype="application/json",
    )


@app.route(route="jobs", methods=["POST"], auth_level=func.AuthLevel.ANONYMOUS)
@openapi(
    summary="Submit a queue-backed job",
    description=(
        "Validates input, enqueues work for background processing, "
        "and stores an accepted job record."
    ),
    responses={202: dict[str, Any], 413: dict[str, Any], 503: dict[str, Any]},
    tags=["async-jobs"],
)
@validate_http(body=JobSubmissionRequest)
def submit_job(req: func.HttpRequest, body: JobSubmissionRequest) -> func.HttpResponse:
    job_id = str(uuid4())
    submitted_at = _utc_now()
    submission = body.model_dump()
    status_url = f"{req.url.rstrip('/')}/{job_id}"

    queue_payload = {
        "job_id": job_id,
        "submitted_at": submitted_at,
        **submission,
    }
    message = serialize_job(queue_payload)
    # Check the size before recording a job that could never be queued.
    if len(message.encode("utf-8")) > MAX_QUEUE_MESSAGE_BYTES:
        return _json_response(
            {"error": "The job exceeds the 48 KiB queue message limit."}, status_code=413
        )

    accepted_status = {
        "job_id": job_id,
        "status": "accepted",
        "job_type": submission["job_type"],
        "customer_id": submission["customer_id"],
        "submitted_at": submitted_at,
        "updated_at": submitted_at,
        "status_url": status_url,
    }
    # Queue first: a job is recorded as accepted only after Storage confirms the message.
    try:
        _send_job_message(message)
    except AzureError:
        logger.exception("Could not confirm that the job was queued", extra={"job_id": job_id})
        # The message can still have arrived, for example when only the response was lost.
        return _json_response(
            {
                "error": (
                    "The queue did not confirm the job. Check status_url before submitting it "
                    "again."
                ),
                "job_id": job_id,
                "status_url": status_url,
            },
            status_code=503,
        )
    _record_accepted_job(job_id, accepted_status)

    logger.info(
        "Accepted queue-backed job",
        extra={
            "job_id": job_id,
            "job_type": submission["job_type"],
            "customer_id": submission["customer_id"],
            "queue_name": QUEUE_NAME,
        },
    )

    return _json_response(
        {
            "status": "accepted",
            "job_id": job_id,
            "status_url": status_url,
            "queue": QUEUE_NAME,
        },
        status_code=202,
    )


@app.route(route="jobs/{job_id}", methods=["GET"], auth_level=func.AuthLevel.ANONYMOUS)
@openapi(
    summary="Get queue-backed job status",
    description="Returns the latest stored status for a submitted job.",
    responses={200: dict[str, Any], 404: dict[str, Any]},
    tags=["async-jobs"],
)
def get_job_status(req: func.HttpRequest) -> func.HttpResponse:
    job_id = req.route_params.get("job_id", "")
    status_payload = _read_job_status(job_id)
    if status_payload is None:
        return _json_response({"error": "Job not found.", "job_id": job_id}, status_code=404)
    return _json_response(status_payload, status_code=200)


@app.queue_trigger(
    arg_name="msg",
    queue_name=QUEUE_NAME,
    connection="AzureWebJobsStorage",
)
def process_job(msg: func.QueueMessage) -> None:
    job = json.loads(msg.get_body().decode("utf-8"))
    job_id = str(job["job_id"])
    started_at = _utc_now()

    logger.info(
        "Starting queue-backed job",
        extra={
            "job_id": job_id,
            "job_type": job.get("job_type"),
            "customer_id": job.get("customer_id"),
        },
    )

    _write_job_status(
        job_id,
        {
            "job_id": job_id,
            "status": "running",
            "job_type": job.get("job_type"),
            "customer_id": job.get("customer_id"),
            "submitted_at": job.get("submitted_at"),
            "started_at": started_at,
            "updated_at": started_at,
        },
    )

    completed_at = _utc_now()
    result = {
        "artifactUrl": f"https://example.invalid/jobs/{job_id}.json",
        "summary": (
            f"Processed {job.get('job_type', 'job')} for {job.get('customer_id', 'unknown')}"
        ),
    }

    _write_job_status(
        job_id,
        {
            "job_id": job_id,
            "status": "completed",
            "job_type": job.get("job_type"),
            "customer_id": job.get("customer_id"),
            "submitted_at": job.get("submitted_at"),
            "started_at": started_at,
            "completed_at": completed_at,
            "updated_at": completed_at,
            "result": result,
        },
    )

    logger.info(
        "Completed queue-backed job",
        extra={
            "job_id": job_id,
            "job_type": job.get("job_type"),
            "customer_id": job.get("customer_id"),
        },
    )
