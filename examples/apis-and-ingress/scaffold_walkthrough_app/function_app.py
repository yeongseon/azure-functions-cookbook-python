from __future__ import annotations

from pathlib import Path

import azure.functions as func
from azure_functions_openapi import register_openapi_routes

from app.core.logging import configure_logging
from app.functions.health import health_blueprint
from app.functions.webhooks import webhooks_blueprint

# azure-functions-scaffold: function imports

configure_logging()

app = func.FunctionApp()
# azure-functions-scaffold: function registrations
app.register_functions(health_blueprint)
app.register_functions(webhooks_blueprint)


# Public documentation is a local/demo choice; restrict or remove these routes before production.
# The /docs, /openapi.json and /openapi.yaml routes honor host.json's extensions.http.routePrefix.
register_openapi_routes(
    app,
    title="scaffold_walkthrough_app",
    version="0.1.0",
    route_prefix=None,
    host_json=Path(__file__).with_name("host.json"),
    auth_level=func.AuthLevel.ANONYMOUS,
)
