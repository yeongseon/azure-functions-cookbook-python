# Azure Functions Python Cookbook

Practical, production-oriented patterns for building Azure Functions with the
Python v2 programming model.

!!! info "What this project is"
    This cookbook is the **dogfood** of the **Azure Functions Python DX Toolkit**.
    Every example is a real, runnable Azure Function. Many opt in to the toolkit
    libraries in production-realistic scenarios; others are plain Azure Functions
    examples with no toolkit package (see [Toolkit usage by recipe](toolkit-usage.md)).
    It is not a runtime library you install as an application dependency.

    Reading `main` or a released snapshot? See [Versions, snapshots, and verification](snapshots-and-verification.md).

Start with [Getting Started](getting-started.md), choose a scenario in **Patterns**,
then inspect [Toolkit composition and decorator order](foundations/toolkit-composition.md)
when adding validation, logging and persistence together. Compatibility is
evidence-specific: [declared, installed and host-tested](compatibility.md) do not
mean deployed Azure verification.

!!! question "I have a working Function. What should I add before production?"
    Start with the [Production upgrade path](foundations/production-upgrade-path.md): a short
    decision guide that separates the baseline from upgrades you only add when needed.

## Why this cookbook exists

Azure Functions documentation is broad, but many teams still need concrete,
copy-adapt-run patterns for common workloads. This cookbook closes that gap by
pairing clear pattern narratives with runnable examples — each of which exercises
the toolkit libraries the way a real application would.

## What you get

- **84 patterns** across 14 categories covering APIs, messaging, orchestration, AI, and more
- **84 runnable example projects** under `examples/`, organized by category
- Dogfood coverage: 45 examples use `azure-functions-logging`, 28 use `azure-functions-openapi`, 26 use `azure-functions-validation`, 9 use `azure-functions-db`
- Production considerations in every pattern
- Mermaid architecture and behavior diagrams

## Azure-native & Functions-first

The cookbook follows a **Functions-first, Azure-native execution model**: choose the trigger that best matches your workload rather than treating Functions as a generic web server:

- **Interactive APIs**: [APIs & Ingress](patterns/apis-and-ingress/index.md) (HTTP trigger; optional APIM backend)
- **Background Tasks**: [Messaging & Pub/Sub](patterns/messaging-and-pubsub/index.md) (Service Bus, Storage Queue)
- **File Ingestion**: [Blob & File Triggers](patterns/blob-and-file-triggers/index.md) (Event Grid-backed blob processing)
- **Database Streams**: [Data & Pipelines](patterns/data-and-pipelines/index.md) (Cosmos DB change feed, CQRS)
- **Complex Workflows**: [Orchestration & Workflows](patterns/orchestration-and-workflows/index.md) (Durable Functions)
- **AI & Agents**: [AI & Agents](patterns/ai-and-agents/index.md) (LangGraph adapter, RAG, persistent checkpoints)

For detailed decision rules, binding vs. SDK analysis, and guided learning paths, see the [Azure-Native Execution Guide](foundations/azure-native-execution.md) and [Pattern Chooser](foundations/pattern-chooser.md).

## Pattern catalog

### APIs & Ingress

- [Hello HTTP Minimal](patterns/apis-and-ingress/hello-http-minimal.md) — minimal route handler
- [HTTP Routing, Query, and Body](patterns/apis-and-ingress/http-routing-query-body.md) — parse params and JSON body
- [HTTP Auth Levels](patterns/apis-and-ingress/http-auth-levels.md) — function vs anonymous vs admin keys
- [GitHub Webhook](patterns/apis-and-ingress/webhook-github.md) — secure signed event ingestion
- [EasyAuth Claims](patterns/apis-and-ingress/auth-easyauth-claims.md) — EasyAuth principal extraction
- [JWT Validation](patterns/apis-and-ingress/auth-jwt-validation.md) — JWT Bearer token validation
- [Multi-Tenant Auth](patterns/apis-and-ingress/auth-multitenant.md) — multi-tenant access control
- [BFF Facade API](patterns/apis-and-ingress/bff-facade-api.md) — backend-for-frontend aggregation
- [Full-Stack CRUD API](patterns/apis-and-ingress/full-stack-crud-api.md) — complete CRUD with toolkit

### Async APIs & Jobs

- [Async HTTP 202 Polling](patterns/async-apis-and-jobs/async-http-202-polling.md) — accepted with polling
- [Queue-Backed Job](patterns/async-apis-and-jobs/queue-backed-job.md) — deferred job processing
- [Callback Completion](patterns/async-apis-and-jobs/callback-completion.md) — async callback pattern

### Messaging & Pub/Sub

- [Queue Producer](patterns/messaging-and-pubsub/queue-producer.md) — enqueue messages via output binding
- [Queue Consumer](patterns/messaging-and-pubsub/queue-consumer.md) — process messages with retry semantics
- [Service Bus Worker](patterns/messaging-and-pubsub/servicebus-worker.md) — durable message processing
- [Event Grid Event Router](patterns/messaging-and-pubsub/eventgrid-event-router.md)
- [Service Bus Topic Fanout](patterns/messaging-and-pubsub/servicebus-topic-fanout.md)
- [Service Bus Sessions](patterns/messaging-and-pubsub/servicebus-sessions.md)
- [Service Bus DLQ Replay](patterns/messaging-and-pubsub/servicebus-dlq-replay.md)
- [Event Grid Domain Events](patterns/messaging-and-pubsub/eventgrid-domain-events.md)

### Streams & Telemetry

- [Event Hub Consumer](patterns/streams-and-telemetry/eventhub-consumer.md) — high-throughput stream processing
- [Event Hub Batch Window](patterns/streams-and-telemetry/eventhub-batch-window.md)
- [Event Hub Checkpoint Replay](patterns/streams-and-telemetry/eventhub-checkpoint-replay.md)

### Blob & File Triggers

- [Blob Upload Processor](patterns/blob-and-file-triggers/blob-upload-processor.md) — react to new blob arrivals
- [Blob Event Grid Trigger](patterns/blob-and-file-triggers/blob-eventgrid-trigger.md) — Event Grid-backed blob trigger

### Scheduled & Background

- [Timer Cron Job](patterns/scheduled-and-background/timer-cron-job.md) — scheduled maintenance and periodic automation

### Orchestration & Workflows

- [Hello Sequence](patterns/orchestration-and-workflows/durable-hello-sequence.md) — basic orchestration chain
- [Fan-Out / Fan-In](patterns/orchestration-and-workflows/durable-fan-out-fan-in.md) — parallel activity execution
- [Human Interaction](patterns/orchestration-and-workflows/durable-human-interaction.md) — approval and wait patterns
- [Entity Counter](patterns/orchestration-and-workflows/durable-entity-counter.md) — stateful entity pattern
- [Retry Pattern](patterns/orchestration-and-workflows/durable-retry-pattern.md) — activity-level retry strategies
- [Determinism Gotchas](patterns/orchestration-and-workflows/durable-determinism-gotchas.md) — pitfalls to avoid
- [Unit Testing](patterns/orchestration-and-workflows/durable-unit-testing.md) — test orchestrations without a host
- [Saga Compensation](patterns/orchestration-and-workflows/saga-compensation.md) — compensating transactions
- [Sub-Orchestration](patterns/orchestration-and-workflows/sub-orchestration.md) — nested orchestrations
- [Async Job Lifecycle](patterns/orchestration-and-workflows/async-job-lifecycle.md) — durable job management

### Reliability

- [Retry and Idempotency](patterns/reliability/retry-and-idempotency.md) — safe retries and deduplication
- [Circuit Breaker](patterns/reliability/circuit-breaker.md) — fault isolation
- [Outbox Pattern](patterns/reliability/outbox-pattern.md) — reliable messaging
- [Poison Message Handling](patterns/reliability/poison-message-handling.md) — dead letter processing
- [Rate Limiting Throttle](patterns/reliability/rate-limiting-throttle.md) — request throttling

### Security & Tenancy

- [Managed Identity (Storage)](patterns/security-and-tenancy/managed-identity-storage.md) — keyless storage access
- [Managed Identity (Service Bus)](patterns/security-and-tenancy/managed-identity-servicebus.md) — keyless bus access
- [Secretless Key Vault](patterns/security-and-tenancy/secretless-keyvault.md) — keyless secrets access
- [Tenant Isolation](patterns/security-and-tenancy/tenant-isolation.md) — multi-tenant data separation

### Runtime & Ops

- [Blueprint Modular App](patterns/runtime-and-ops/blueprint-modular-app.md) — split handlers across modules
- [Output Binding vs SDK](patterns/runtime-and-ops/output-binding-vs-sdk.md) — when to use bindings vs direct calls
- [host.json Tuning](patterns/runtime-and-ops/host-json-tuning.md) — concurrency and retry knobs
- [Concurrency Tuning](patterns/runtime-and-ops/concurrency-tuning.md) — worker process and thread settings
- [Observability Tracing](patterns/runtime-and-ops/observability-tracing.md) — distributed tracing
- [Cold Start Mitigation](patterns/runtime-and-ops/cold-start-mitigation.md) — warm-up strategies

### Data & Pipelines

- [Change Feed Processor](patterns/data-and-pipelines/change-feed-processor.md) — Cosmos DB downstream sync
- [DB Input and Output](patterns/data-and-pipelines/db-input-output.md) — database CRUD with azure-functions-db-python
- [File Processing Pipeline](patterns/data-and-pipelines/file-processing-pipeline.md)
- [CQRS Read Projection](patterns/data-and-pipelines/cqrs-read-projection.md)
- [SQLAlchemy REST Pagination](patterns/data-and-pipelines/sqlalchemy-rest-pagination.md)
- [ETL Enrichment](patterns/data-and-pipelines/etl-enrichment.md)

### AI & Agents

- [MCP Server](patterns/ai-and-agents/mcp-server-example.md) — Model Context Protocol server example
- [LangGraph Agent](patterns/ai-and-agents/langgraph-agent.md) — LangGraph RAG agent
- [RAG Knowledge API](patterns/ai-and-agents/rag-knowledge-api.md) — RAG API shape with a local retrieval stub
- [LangGraph RAG Agent](patterns/ai-and-agents/langgraph-rag-agent.md) — LangGraph agent deployment
- [Azure OpenAI Direct Chat](patterns/ai-and-agents/openai-direct-chat.md) — chat completion endpoint
- [Durable AI Pipeline](patterns/ai-and-agents/durable-ai-pipeline.md) — multi-step AI orchestration
- [Streaming AI Response](patterns/ai-and-agents/streaming-ai-response.md) — SSE streaming from Azure OpenAI
- [AI Image Generation](patterns/ai-and-agents/ai-image-generation.md) — DALL-E 3 image generation
- [Embedding Vector Search](patterns/ai-and-agents/embedding-vector-search.md) — embeddings + vector search
- [Azure RAG Path](patterns/ai-and-agents/azure-rag-path.md) — Blob events to Azure AI Search to an agent, composed from existing recipes
- [Blob RAG Ingestion](patterns/ai-and-agents/blob-rag-ingestion.md) — Event Grid blob trigger that chunks, embeds and indexes documents

### Guides

- [Local Run and Direct Invoke](guides/local-run-and-direct-invoke.md) — test without deploying
- [Scaffold Quick Start](guides/scaffold-quick-start.md) — generate projects with afs
- [Testing Patterns](guides/testing-patterns.md) — unit, integration, and e2e testing

## Quick start

```bash
git clone https://github.com/yeongseon/azure-functions-cookbook-python.git
cd azure-functions-cookbook-python
python -m venv .venv
source .venv/bin/activate
```

Run one example:

```bash
cd examples/apis-and-ingress/hello_http_minimal
pip install -e .
func start
```

Then test:

```bash
curl http://localhost:7071/api/hello
```

## Recommended learning path

1. [Installation](installation.md)
2. [Getting Started](getting-started.md)
3. [Patterns Overview](patterns/index.md)
4. Pick one deep-dive pattern page
5. Run the matching `examples/<category>/<name>` project
6. Validate with [Testing](testing.md)

## Repository map

```text
docs/patterns/   Pattern deep-dives organized by category
docs/foundations/ Core concepts (execution model, triggers & bindings)
docs/reference/   Reference pages (durable functions, etc.)
docs/guides/      Practical guides (deployment, identity, IaC, scaffold)
examples/         Runnable Azure Functions app implementations
```

## Ecosystem projects

These companion projects are **optional accelerators** — the cookbook works independently without them:

- [`azure-functions-scaffold-python`](https://github.com/yeongseon/azure-functions-scaffold-python) — project bootstrap from known templates
- [`azure-functions-validation-python`](https://github.com/yeongseon/azure-functions-validation-python) — request/response validation helpers
- [`azure-functions-openapi-python`](https://github.com/yeongseon/azure-functions-openapi-python) — generated API contracts and Swagger UI
- [`azure-functions-logging-python`](https://github.com/yeongseon/azure-functions-logging-python) — structured telemetry and diagnostics
- [`azure-functions-doctor-python`](https://github.com/yeongseon/azure-functions-doctor-python) — local environment diagnosis
- [`azure-functions-db-python`](https://github.com/yeongseon/azure-functions-db-python) — database integration helpers
- [`azure-functions-langgraph-python`](https://github.com/yeongseon/azure-functions-langgraph-python) — LangGraph agent deployment

## Contributing and quality

If you want to improve patterns or examples:

- Use [Development](development.md) for workflow
- Use [Testing](testing.md) before submitting changes
- Follow [Contributing Guidelines](contributing.md)

## Additional references

- Core concepts: [Foundations](foundations/index.md)
- I have a working Function. What should I add before production? [Production upgrade path](foundations/production-upgrade-path.md)
- Planned expansion: [Roadmap](roadmap.md)
- Common failures and fixes: [Troubleshooting](troubleshooting.md)
- Frequently asked questions: [FAQ](faq.md)

!!! tip
    The fastest path to value is: pick one pattern, run its example, then adapt
    for your production constraints.
