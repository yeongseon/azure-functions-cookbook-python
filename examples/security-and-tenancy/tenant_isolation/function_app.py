# pyright: reportMissingImports=false, reportUnknownVariableType=false, reportUnknownMemberType=false, reportUnknownParameterType=false, reportUnknownArgumentType=false, reportUntypedBaseClass=false, reportUntypedFunctionDecorator=false, reportAny=false, reportMissingTypeArgument=false

from __future__ import annotations

import base64
import json
import os
import re

import azure.functions as func
from azure_functions_db import DbReader
from azure_functions_logging import JsonFormatter, get_logger, setup_logging, with_context
from azure_functions_openapi import openapi
from azure_functions_validation import validate_http
from pydantic import BaseModel, Field

setup_logging(format="json", functions_formatter=JsonFormatter())
logger = get_logger(__name__)

app = func.FunctionApp(http_auth_level=func.AuthLevel.FUNCTION)


_TENANT_ID_PATTERN = re.compile(r"[a-z0-9][a-z0-9-]{0,62}")


class TenantConflictError(ValueError):
    pass


class TenantInvoiceQuery(BaseModel):
    customer_id: str | None = None
    status: str | None = None
    limit: int = Field(default=20, ge=1, le=100)


class TenantInvoice(BaseModel):
    invoice_id: str
    customer_id: str
    status: str
    amount: float


class TenantInvoiceListResponse(BaseModel):
    tenant_id: str
    count: int
    items: list[TenantInvoice]


def _decode_jwt_without_validation(token: str) -> dict:
    parts = token.split(".")
    if len(parts) != 3:
        return {}

    try:
        header = json.loads(_b64url_decode(parts[0]))
        claims = json.loads(_b64url_decode(parts[1]))
    except (ValueError, json.JSONDecodeError):
        return {}
    # An unsigned token proves nothing; refuse it outright.
    if not isinstance(header, dict) or str(header.get("alg", "none")).strip().lower() == "none":
        return {}
    return claims if isinstance(claims, dict) else {}


def _b64url_decode(segment: str) -> str:
    padding = "=" * (-len(segment) % 4)
    return base64.urlsafe_b64decode(segment + padding).decode("utf-8")


def _normalize_tenant_key(tenant_id: str) -> str:
    return tenant_id.upper().replace("-", "_")


def _validated_tenant_id(raw: str) -> str:
    # Validate the raw value as-is: no strip, no case folding, so different
    # spellings can never alias one tenant database.
    if not _TENANT_ID_PATTERN.fullmatch(raw):
        raise ValueError("Tenant context is invalid.")
    return raw


def resolve_tenant_id(req: func.HttpRequest) -> str:
    """Resolve the tenant from the bearer token claim.

    ``X-Tenant-ID`` is client-controlled, so it is ignored unless
    ``TENANT_TRUST_GATEWAY_HEADER=true``, which is only safe when a trusted
    gateway overwrites the header on every request. When both a token claim
    and a trusted header are present they must agree.
    """
    claim_tenant = ""
    authorization = req.headers.get("Authorization", "")
    if authorization.lower().startswith("bearer "):
        claims = _decode_jwt_without_validation(authorization.split(" ", 1)[1].strip())
        claim_tenant = str(claims.get("tid") or claims.get("tenant_id") or "")

    header_tenant = ""
    if os.getenv("TENANT_TRUST_GATEWAY_HEADER", "").strip().lower() == "true":
        header_tenant = req.headers.get("X-Tenant-ID", "")

    if claim_tenant and header_tenant and claim_tenant != header_tenant:
        raise TenantConflictError("Tenant header does not match the token.")
    chosen = claim_tenant or header_tenant
    if not chosen:
        raise ValueError("Tenant context is missing. Provide a bearer token with tid.")
    return _validated_tenant_id(chosen)


def resolve_tenant_db_url(tenant_id: str) -> str:
    setting_name = f"TENANT_{_normalize_tenant_key(tenant_id)}_DB_URL"
    db_url = os.getenv(setting_name, "").strip()
    if not db_url:
        raise LookupError("No database is configured for this tenant.")
    return db_url


@app.route(route="tenant/invoices/query", methods=["POST"])
@openapi(
    summary="Query invoices from a tenant-isolated database",
    responses={400: None, 403: None, 404: None},
    tags=["security", "tenancy", "db"],
)
@with_context
@validate_http(body=TenantInvoiceQuery, response_model=TenantInvoiceListResponse)
def query_tenant_invoices(
    req: func.HttpRequest,
    body: TenantInvoiceQuery,
    context: func.Context,
) -> func.HttpResponse:
    try:
        tenant_id = resolve_tenant_id(req)
    except ValueError as exc:
        status_code = 403 if isinstance(exc, TenantConflictError) else 400
        logger.warning("Rejected request without valid tenant context", extra={"reason": str(exc)})
        return func.HttpResponse(
            body=json.dumps({"error": str(exc)}),
            status_code=status_code,
            mimetype="application/json",
        )

    try:
        tenant_db_url = resolve_tenant_db_url(tenant_id)
    except LookupError as exc:
        logger.warning(
            "Rejected request for unmapped tenant",
            extra={"tenant_id": tenant_id, "reason": str(exc)},
        )
        return func.HttpResponse(
            body=json.dumps({"error": str(exc)}),
            status_code=404,
            mimetype="application/json",
        )

    # inject_reader's url contract is a fixed string resolved at decoration
    # time (only %VAR% env-var substitution, no callable support), so it
    # cannot carry a per-request tenant URL. DbReader is constructed here
    # instead, after the tenant's own URL has already been resolved (#370).
    with DbReader(url=tenant_db_url, table="invoices") as reader:
        rows = reader.query("SELECT * FROM invoices", params={})

    filtered_rows = [
        row
        for row in rows
        if (body.customer_id is None or row.get("customer_id") == body.customer_id)
        and (body.status is None or row.get("status") == body.status)
    ][: body.limit]

    response = TenantInvoiceListResponse(
        tenant_id=tenant_id,
        count=len(filtered_rows),
        items=[TenantInvoice(**row) for row in filtered_rows],
    )
    logger.info(
        "Queried tenant invoices",
        extra={"tenant_id": tenant_id, "count": response.count, "limit": body.limit},
    )
    return func.HttpResponse(
        body=response.model_dump_json(),
        mimetype="application/json",
        status_code=200,
    )
