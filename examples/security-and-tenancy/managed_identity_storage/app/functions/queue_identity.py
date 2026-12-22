"""Queue trigger using identity-based storage connections."""

from __future__ import annotations

import logging

import azure.functions as func

logger = logging.getLogger(__name__)
queue_identity_blueprint = func.Blueprint()


@queue_identity_blueprint.function_name(name="queue_identity_trigger")
@queue_identity_blueprint.queue_trigger(
    arg_name="message",
    queue_name="tasks",
    connection="AzureWebJobsStorage",
)
def queue_identity_trigger(message: func.QueueMessage) -> None:
    """Process queue messages using identity-based connection."""
    message.get_body().decode("utf-8")
    logger.info("Processed storage queue message from tasks")
