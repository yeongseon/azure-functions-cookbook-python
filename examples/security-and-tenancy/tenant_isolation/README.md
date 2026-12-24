# Tenant Isolation

📖 [Full documentation](https://yeongseon.dev/azure-functions-python/cookbook/patterns/security-and-tenancy/tenant-isolation/)

HTTP recipe for resolving tenant context from a bearer token claim,
then querying a tenant-specific database with `azure-functions-db-python`.

## Integrations

- `azure-functions-db-python`
- `azure-functions-validation-python`
- `azure-functions-openapi-python`
- `azure-functions-logging-python`

## Environment Variables

| Variable | Purpose | Example |
|----------|---------|---------|
| `TENANT_TENANT_A_DB_URL` | Tenant A SQLAlchemy connection string | `postgresql+psycopg://user:pass@localhost:5432/tenant_a` |
| `TENANT_TENANT_B_DB_URL` | Tenant B SQLAlchemy connection string | `postgresql+psycopg://user:pass@localhost:5432/tenant_b` |

The function converts `tenant-a` into `TENANT_TENANT_A_DB_URL`.

## Run Locally

```bash
cd examples/security-and-tenancy/tenant_isolation
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp local.settings.json.example local.settings.json
```

For the PostgreSQL examples, install the optional driver in the same virtual environment:

```bash
pip install "azure-functions-db[postgres]>=0.8.1"
```

Create each tenant database separately, update its existing database URL, and run [schema.postgresql.sql](schema.postgresql.sql) in **each** database. The binding reads the existing `invoices` table; add invoice rows to the relevant tenant database before querying. These steps do not change tenant resolution or token verification.

```bash
func start
```

## Request Example

```bash
curl -s -X POST "http://localhost:7071/api/tenant/invoices/query" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <token whose tid claim is tenant-a>" \
  -d '{"customer_id":"cust-7","limit":2}' | python -m json.tool
```

## Expected Response

```json
{
  "tenant_id": "tenant-a",
  "count": 2,
  "items": [
    {
      "invoice_id": "inv-100",
      "customer_id": "cust-7",
      "status": "open",
      "amount": 125.0
    },
    {
      "invoice_id": "inv-101",
      "customer_id": "cust-7",
      "status": "paid",
      "amount": 90.0
    }
  ]
}
```

## Notes

- The sample decodes JWT claims only to extract tenant context and does **not** verify the signature, so it is not an isolation boundary until you validate signature, issuer, and audience. Unsigned (`alg: none`) tokens are refused.
- `X-Tenant-ID` is client-controlled and is ignored. Set `TENANT_TRUST_GATEWAY_HEADER=true` only behind a trusted gateway that overwrites the header on every request; a header that disagrees with the token claim returns `403`.
- Tenant IDs are validated exactly as sent: lowercase letters, digits, and hyphens (up to 63 characters). Uppercase, surrounding whitespace, tabs and anything else return `400`; nothing is normalized. Errors never echo the caller's input.
- Keep a separate database per tenant to avoid accidental cross-tenant reads.
- Return an error when tenant mapping is missing instead of falling back to a shared default.

## OpenAPI status

The recipe does not expose an OpenAPI route. With OpenAPI 0.32.2, app-aware
generation reports a conflict between the explicit empty `400` response and
the validation error schema. A generated OpenAPI contract is not currently
verified for this recipe.
