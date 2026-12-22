# Managed Identity Storage

> **Trigger**: Queue | **State**: stateless | **Guarantee**: at-least-once | **Difficulty**: advanced

The [Managed Identity Storage recipe](https://github.com/yeongseon/azure-functions-cookbook-python/tree/main/examples/security-and-tenancy/managed_identity_storage) reads messages from the `tasks` queue using `connection="AzureWebJobsStorage"`. The same setting supplies the Functions host's storage. The binding does not change between environments.

- **Local:** Set `AzureWebJobsStorage=UseDevelopmentStorage=true` with a running Azurite instance. Follow the [recipe's local setup](https://github.com/yeongseon/azure-functions-cookbook-python/blob/main/examples/security-and-tenancy/managed_identity_storage/README.md#run-locally), create the `tasks` queue, and enqueue a base64-encoded UTF-8 message.
- **Azure:** Enable managed identity and, for standard Azure public cloud endpoints, replace the `AzureWebJobsStorage` connection string with `AzureWebJobsStorage__accountName`. Do not set both. For other endpoints use the documented service URIs. Grant the identity host storage and queue trigger roles as described in the [recipe's deployed setup](https://github.com/yeongseon/azure-functions-cookbook-python/blob/main/examples/security-and-tenancy/managed_identity_storage/README.md#configure-a-deployed-app). Local Azurite does not verify managed identity or RBAC.

The trigger logs `Processed storage queue message from tasks` without including the message body. Queue deliveries are at-least-once; make any real side effects idempotent and monitor poison messages.

## Production Considerations

- Watch the backlog and storage transaction limits when scaling.
- Retain a way to inspect failed deliveries without logging queue payloads.
- Prefer least-privilege RBAC and restrict public network access where feasible.

## Related Links

- [Managed Identity Service Bus](./managed-identity-servicebus.md)
- [Queue Consumer](../messaging-and-pubsub/queue-consumer.md)
- [Azure Functions identity-based connections](https://learn.microsoft.com/azure/azure-functions/manage-connections)
