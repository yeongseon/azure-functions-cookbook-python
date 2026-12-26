# Managed Identity Storage

[Full documentation](https://yeongseon.dev/azure-functions-python/cookbook/patterns/security-and-tenancy/managed-identity-storage/)

The Storage Queue trigger reads `tasks` through `AzureWebJobsStorage`, the same connection used by the Functions host.

## Run locally

Use Python 3.11+, Azure Functions Core Tools v4, and a running [Azurite](https://learn.microsoft.com/azure/storage/common/storage-use-azurite) instance.

```bash
cd examples/security-and-tenancy/managed_identity_storage
python -m venv .venv
source .venv/bin/activate
pip install -e .
cp local.settings.json.example local.settings.json
func start
```

Create the `tasks` queue in Azurite and send a base64-encoded UTF-8 message. The host logs `Processed storage queue message from tasks` without including the message body. The sample uses `AzureWebJobsStorage=UseDevelopmentStorage=true`; this verifies local processing, not managed identity.

## Configure a deployed app

Enable a managed identity on the Function App. In Azure public cloud with standard storage endpoints, replace the exact `AzureWebJobsStorage` connection string app setting with `AzureWebJobsStorage__accountName=<storage-account-name>`. Do not set both. For sovereign clouds or custom DNS, use the documented service URI settings instead.

The identity needs host storage permissions (Storage Blob Data Owner) and permissions to read and process messages in the `tasks` queue (Storage Queue Data Reader and Storage Queue Data Message Processor, or equivalent). See [Configure connections to remote services in Azure Functions](https://learn.microsoft.com/azure/azure-functions/manage-connections) for role scopes and hosting requirements. The local example does not verify Entra or RBAC.
