# Managed Identity Service Bus

📖 [Full documentation](https://yeongseon.dev/azure-functions-python/cookbook/patterns/security-and-tenancy/managed-identity-servicebus/)

This recipe shows a Service Bus queue trigger using `connection="ServiceBusConnection"`.

## Prerequisites

- Python 3.11+
- [Azure Functions Core Tools v4](https://learn.microsoft.com/azure/azure-functions/functions-run-local)
- [Azurite](https://learn.microsoft.com/azure/storage/common/storage-use-azurite) (local Storage emulator)
- An Azure Service Bus namespace with a queue named `orders` and a connection string with Listen permission for the local example

## Environment Variables

| Variable | Purpose | Example |
|----------|---------|---------|
| `ServiceBusConnection` | Service Bus connection string (classic) | `Endpoint=sb://<namespace>.servicebus.windows.net/;SharedAccessKeyName=<name>;SharedAccessKey=<key>` |
| `ServiceBusConnection__fullyQualifiedNamespace` | Namespace for managed identity | `<namespace>.servicebus.windows.net` |

Use **either** `ServiceBusConnection` (connection string) **or** `ServiceBusConnection__fullyQualifiedNamespace` (managed identity), not both.

Set in `local.settings.json` under `Values`. The sample uses the connection string form; replace its placeholder before starting. For a deployed app with managed identity, remove the connection string and set the namespace form in the app settings.

## Connection Setting Patterns

- Connection string pattern:
  - `ServiceBusConnection="Endpoint=sb://..."`
- Managed identity pattern:
  - `ServiceBusConnection__fullyQualifiedNamespace="<ns>.servicebus.windows.net"`

The `__fullyQualifiedNamespace` suffix enables identity-based binding resolution for Service Bus.

## Run Locally

```bash
cd examples/security-and-tenancy/managed_identity_servicebus
python -m venv .venv
source .venv/bin/activate
pip install -e .
cp local.settings.json.example local.settings.json
# Replace the ServiceBusConnection placeholder and start Azurite.
func start
```

## Expected Output

- Queue messages on `orders` trigger the function and log processing status.
- When using managed identity, ensure the identity has **Azure Service Bus Data Receiver** role.
