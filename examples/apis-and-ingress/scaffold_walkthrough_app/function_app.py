from __future__ import annotations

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
# The committed recipe uses the default /api host prefix; retain compatibility with the
# Cookbook's minimum OpenAPI version (0.30.0). Fresh scaffold output uses auto discovery.
register_openapi_routes(
    app,
    title="scaffold_walkthrough_app",
    version="0.1.0",
    route_prefix="/api",
    auth_level=func.AuthLevel.ANONYMOUS,
)
