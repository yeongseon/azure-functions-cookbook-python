# Tenant Isolation

> **Trigger**: HTTP | **State**: stateless | **Guarantee**: request-response | **Difficulty**: advanced

## Overview

This recipe demonstrates per-request tenant isolation in an Azure Functions Python v2 app.
The function resolves a tenant ID from the bearer token claim,
maps that tenant to isolated infrastructure, and executes the request against the tenant's own database.

The example combines the `db`, `validation`, `openapi`, and `logging` integrations so the handler stays declarative while tenant routing remains visible and auditable.

## When to Use

- You run a shared control plane with tenant-dedicated data stores.
- You need to route each request to tenant-specific resources at runtime.
- You want a single HTTP endpoint that can serve multiple tenants without mixing data.
- You need structured logs and validated inputs around tenant resolution.

## When NOT to Use

- Your workload is truly single-tenant and can bind to one fixed database.
- Tenant boundaries are enforced upstream and the function never needs tenant context.
- You need cross-tenant analytics or fan-out queries in the request path.
- Your isolation model is row-level security in one shared database rather than tenant-specific resources.

## Architecture

```mermaid
flowchart LR
    request[HTTP request] --> resolver[Tenant resolver\nJWT claim]
    resolver --> policy[Validate tenant mapping]
    policy --> db1[(Tenant A DB)]
    policy --> db2[(Tenant B DB)]
    policy --> dbn[(Tenant N DB)]
    db1 --> response[HTTP response]
    db2 --> response
    dbn --> response
```

## Behavior

```mermaid
sequenceDiagram
    participant Client
    participant Function as HTTP function
    participant Resolver as Tenant resolver
    participant Config as App settings
    participant DB as Tenant database

    Client->>Function: POST /api/tenant/invoices/query
    Function->>Resolver: Read JWT tid claim
    Resolver-->>Function: tenant-a
    Function->>Config: Resolve TENANT_TENANT_A_DB_URL
    Config-->>Function: SQLAlchemy URL
    Function->>DB: Query tenant-local invoices
    DB-->>Function: tenant-scoped rows
    Function-->>Client: 200 JSON response
```

## Prerequisites

- Python 3.11+
- Azure Functions Core Tools v4
- `azure-functions-db-python`
- `azure-functions-validation-python`
- `azure-functions-openapi-python`
- `azure-functions-logging-python`
- One database per tenant with a compatible `invoices` table

## Project Structure

```text
examples/security-and-tenancy/tenant_isolation/
|-- function_app.py
|-- host.json
|-- local.settings.json.example
|-- pyproject.toml
`-- README.md
```

## Implementation

The tenant resolver reads the tenant from the bearer token claim only:

1. Read `tid` or `tenant_id` from the bearer token payload (unsigned `alg: none` tokens are refused).
2. `X-Tenant-ID` is client-controlled and is ignored. Set `TENANT_TRUST_GATEWAY_HEADER=true` only when a trusted gateway overwrites that header on every request; if a token claim is also present they must agree (otherwise `403`).
3. Validate the raw tenant ID (lowercase letters, digits and hyphens only; no case folding or whitespace trimming) and convert it into a tenant-specific app setting name such as `TENANT_TENANT_A_DB_URL`.
4. Pass that database URL into `azure-functions-db-python` so the injected reader targets the correct store.

```python
def resolve_tenant_id(req: func.HttpRequest) -> str:
    claim_tenant = tenant_from_bearer_claim(req)  # tid / tenant_id, decoded without signature check
    header_tenant = ""
    if os.getenv("TENANT_TRUST_GATEWAY_HEADER", "").lower() == "true":
        header_tenant = req.headers.get("X-Tenant-ID", "")
    if claim_tenant and header_tenant and claim_tenant != header_tenant:
        raise TenantConflictError("Tenant header does not match the token.")
    chosen = claim_tenant or header_tenant
    if not chosen:
        raise ValueError("Tenant context is missing.")
    return validated(chosen)  # raw value must match [a-z0-9][a-z0-9-]{0,62}; nothing is normalized
```

The HTTP handler validates the JSON body, emits structured logs, and returns tenant-scoped rows from the isolated database.

## Run Locally

Follow the [recipe setup instructions](https://github.com/yeongseon/azure-functions-cookbook-python/blob/main/examples/security-and-tenancy/tenant_isolation/README.md#run-locally) to select the driver and prepare the database before starting the host.

Configure one setting per tenant:

```json
{
  "Values": {
    "TENANT_TENANT_A_DB_URL": "postgresql+psycopg://user:pass@localhost:5432/tenant_a",
    "TENANT_TENANT_B_DB_URL": "postgresql+psycopg://user:pass@localhost:5432/tenant_b"
  }
}
```

## Expected Output

```text
POST /api/tenant/invoices/query
Authorization: Bearer <token with tid=tenant-a>

-> 200 {
     "tenant_id": "tenant-a",
     "count": 2,
     "items": [
       {"invoice_id": "inv-100", "customer_id": "cust-7", "status": "open", "amount": 125.0},
       {"invoice_id": "inv-101", "customer_id": "cust-7", "status": "paid", "amount": 90.0}
     ]
   }
```

## Production Considerations

- **Isolation model**: tenant-specific databases provide stronger blast-radius reduction than shared tables, but increase provisioning and migration overhead.
- **Tenant registry**: move tenant-to-resource mapping to App Configuration, Key Vault, or a control-plane database when static app settings become hard to manage.
- **JWT handling**: the sample only decodes claims for routing and does not verify the signature, so a forged token with a valid shape is still accepted. This recipe is not an isolation boundary until you validate signature, issuer, audience, and tenant policy before trusting the token. Never let the client choose the tenant: `X-Tenant-ID` is ignored unless a trusted gateway sets it (`TENANT_TRUST_GATEWAY_HEADER=true`).
- **Observability**: log tenant ID, request correlation, and selected resource without logging secrets or raw tokens.
- **Fail closed**: return an error when tenant context is missing or unmapped; never fall back to a default shared database.

## Related Links

- [Multi-tenant SaaS](https://learn.microsoft.com/en-us/azure/architecture/guide/multitenant/overview)
- [DB Input and Output Bindings](../data-and-pipelines/db-input-output.md)
- [JWT Bearer Validation](../apis-and-ingress/auth-jwt-validation.md)
