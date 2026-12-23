from __future__ import annotations

import io
import os
from urllib.parse import unquote, urlparse

import azure.functions as func
from azure_functions_logging import JsonFormatter, get_logger, setup_logging, with_context

setup_logging(format="json", functions_formatter=JsonFormatter())
logger = get_logger(__name__)
app = func.FunctionApp()


def _blob_parts(blob_url: str) -> tuple[str, str]:
    parsed = urlparse(blob_url)
    path_parts = parsed.path.lstrip("/").split("/", 1)
    if len(path_parts) != 2:
        raise ValueError(f"Unexpected blob URL: {blob_url}")
    # See blob_csv_to_table's identical helper: the URL path is
    # percent-encoded, and BlobClient.from_connection_string encodes its
    # blob_name argument itself, so the raw encoded segment must be
    # unquoted first to avoid double-encoding the logical blob name.
    return path_parts[0], unquote(path_parts[1])


def _generate_thumbnail(source_bytes: bytes) -> tuple[bytes, str]:
    """Return the thumbnail bytes and their content type."""
    from PIL import Image, ImageOps

    source = Image.open(io.BytesIO(source_bytes))
    image_format = source.format or "PNG"
    # Apply the camera's EXIF rotation, which the saved thumbnail would otherwise lose.
    image = ImageOps.exif_transpose(source)
    image.thumbnail((320, 320))
    buffer = io.BytesIO()
    image.save(buffer, format=image_format)
    return buffer.getvalue(), Image.MIME.get(image_format, "application/octet-stream")


@app.function_name(name="blob_thumbnail_generator")
@app.event_grid_trigger(arg_name="event")
@with_context
def blob_thumbnail_generator(event: func.EventGridEvent, context: func.Context) -> None:
    data = event.get_json()
    blob_url = str(data["url"])
    source_container, blob_name = _blob_parts(blob_url)
    output_container = os.getenv("THUMBNAIL_CONTAINER", "thumbnails")

    from azure.storage.blob import BlobClient, ContentSettings

    connection = os.environ["AzureWebJobsStorage"]
    source_blob = BlobClient.from_connection_string(
        connection, container_name=source_container, blob_name=blob_name
    )
    output_blob = BlobClient.from_connection_string(
        connection, container_name=output_container, blob_name=blob_name
    )

    thumbnail_bytes, content_type = _generate_thumbnail(source_blob.download_blob().readall())
    output_blob.upload_blob(
        thumbnail_bytes,
        overwrite=True,
        content_settings=ContentSettings(content_type=content_type),
    )
    logger.info(
        "Generated thumbnail from blob event",
        extra={
            "source_container": source_container,
            "blob_name": blob_name,
            "output_container": output_container,
        },
    )
