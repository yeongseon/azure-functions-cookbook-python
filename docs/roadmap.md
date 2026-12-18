# Roadmap

The Azure Functions Python Cookbook is a mission-driven project aimed at providing the most comprehensive, production-ready, and well-tested collection of patterns for Azure Functions development with Python. This roadmap outlines the direction of the project and its current status.

## Current Status

Snapshot releases are published via [GitHub Releases](https://github.com/yeongseon/azure-functions-cookbook-python/releases) rather than a fixed version string. The catalog covers 84 production-ready recipes (catalog coverage across 14 categories, not blanket production certification) spanning major Azure Functions trigger types, Durable Functions orchestration patterns, and cross-cutting concerns.

> **Verification scope:** Each recipe declares its highest CI-backed level in `recipe.yaml`—distinguishing `docs` (documentation/import only), `unit` (per-recipe pytest checks), Azurite storage integration tests where applicable, and `func-host` (representative Functions host smoke tests). No recipe is verified against a deployed Azure environment (`azure`); see [Stability and compatibility](stability-and-compatibility.md) and [Snapshots and verification](snapshots-and-verification.md).

## Phase 1: Foundation (COMPLETE)

The primary goal of this phase was to build the infrastructure required to support a long-term, high-quality documentation project.

- Repository structure and organization established using modern Python standards.
- Continuous Integration (CI/CD) with multi-version Python testing (3.11–3.14), CodeQL, SBOM, and security workflows.
- Documentation site architecture using MkDocs Material theme for a modern, searchable experience.
- Recipe template and formal contract definition to ensure all recipes are consistent and complete.
- Internationalization support with translated READMEs for Korean, Japanese, and Chinese audiences.
- Development tooling integration (Ruff, Mypy, Pytest, Bandit, Hatch, pre-commit).

---

## Phase 2: Recipe Content (COMPLETE)

This phase established the baseline recipe catalog across all major Azure Functions trigger types.

- ✅ **84 recipes** documented as catalog coverage across the 14 categories (scoped by each recipe's declared `verification` level: `docs`, `unit`, or `func-host`).
- ✅ **84 runnable example projects** with `pyproject.toml`, `function_app.py`, and local run instructions.
- ✅ Deep-dive production notes covering performance, scaling, retries, and security.
- ✅ Mermaid architectural diagrams for pattern visualization.
- ✅ Repository lint, type-check, and structural smoke validation.
- ✅ Comprehensive trigger coverage: HTTP, Timer, Queue, Blob, Service Bus, Event Hub, Cosmos DB.
- ✅ Durable Functions coverage: chaining, fan-out/fan-in, human interaction, entities, retry, determinism, testing.
- ✅ Advanced patterns: Blueprint modular apps, managed identity, host.json tuning, concurrency tuning.
- ✅ AI integration: MCP Server recipe and LangGraph agent integration.

---

## Phase 3: Production Depth (IN PROGRESS)

Now that catalog coverage is broad, this phase continues hardening recipes and verification depth for teams moving from local development to production:

- [x] **Authentication & Authorization**: HTTP auth with Entra ID / Easy Auth / JWT patterns.
- [x] **Observability & Messaging Patterns**: Application Insights/tracing patterns, Service Bus topics/sessions/DLQ replay, and Event Grid blob patterns delivered as catalog recipes (host/Azure validation varies per `recipe.yaml`).
- [x] **Functions-Host Smoke Subset**: Representative HTTP/host smoke lane running in CI (`func-host` level).
- [ ] **Deployment Recipes**: Deployment slots, app settings management, and dedicated IaC deployment walkthroughs (Bicep/Terraform).
- [ ] **Event Grid Custom Events**: Beyond blob triggers — custom event publishing and subscribing.
- [ ] **Expanded End-to-End CI & Azurite Validation**: Broaden Azurite integration and `func-host` execution coverage across more recipes beyond unit/import checks (live Azure deployment remains out of CI scope).
- [ ] **Per-recipe quick-start improvements**: Prerequisites matrix, required env vars, and expected output for every example.

---

## Phase 4: Azure-Native & Functions-First Evolution (ACTIVE)

Tracked under umbrella issue **[#347](https://github.com/yeongseon/azure-functions-cookbook-python/issues/347)** (*chore(roadmap): make the cookbook Azure-native and Functions-first*).

The goal is discoverability and concern-driven composition: help learners choose the right Azure-native trigger, binding, or orchestration model rather than defaulting to monolithic HTTP wrappers.

### Guiding Principles
1. **Functions-first, not HTTP-first**: Choose the trigger/binding/orchestration model that best fits the workload rather than treating Functions as an HTTP web framework.
2. **Azure-native, not Azure-maximalist**: Prefer Managed Identity/Entra ID, Key Vault references, and Application Insights; avoid adding cloud services purely for diagram complexity.
3. **Composition over duplication**: Reuse existing recipes and link them directly instead of creating monolithic sample apps.
4. **Toolkit packages keep their boundaries**: `azure-functions-langgraph` is a deployment runtime adapter; agent logic lives in application recipes.
5. **Explicit production path with minimal first-run**: Credential-free local baselines with explicit, concern-driven production upgrades.

### Child Issues Under #347

- [x] **[#348: docs(ai): add an Azure-native agent learning path across existing recipes](https://github.com/yeongseon/azure-functions-cookbook-python/issues/348)** — Landed in [Agent Learning Path](patterns/ai-and-agents/learning-path.md).
- [ ] **[#349: feat(recipes): add an event-driven LangGraph agent with Azure Service Bus](https://github.com/yeongseon/azure-functions-cookbook-python/issues/349)** — Initial `unit`-verified recipe landed in [Service Bus LangGraph Agent](patterns/ai-and-agents/servicebus-langgraph-agent.md); issue remains open pending Functions-host/integration proof.
- [ ] **[#350: feat(recipes): add a Durable Functions agent workflow with approval and bounded long-running work](https://github.com/yeongseon/azure-functions-cookbook-python/issues/350)** (`priority: medium`, `size: XL`) — Remaining open child integration.
- [x] **[#351: docs(ai): compose an end-to-end Azure RAG path from Blob events to Azure AI Search and an agent](https://github.com/yeongseon/azure-functions-cookbook-python/issues/351)** — Landed in [Azure RAG Path](patterns/ai-and-agents/azure-rag-path.md) and [Blob RAG Ingestion](patterns/ai-and-agents/blob-rag-ingestion.md).
- [x] **[#352: docs(architecture): add a production Azure Functions reference path for identity, edge, and observability](https://github.com/yeongseon/azure-functions-cookbook-python/issues/352)** — Landed in [Production Upgrade Path](foundations/production-upgrade-path.md).

---

## Phase 5: Tooling & Community Integration (PLANNED)

- [ ] Recipe metadata in machine-readable format for developer tools (`recipes.json`).
- [ ] Scaffold integration: generate projects directly from recipes with `azure-functions-scaffold`.
- [ ] Automated example validation against latest upstream SDK releases.
- [ ] Community recipe intake and scenario request workflows.

---

## Non-Goals

To maintain focus and ensure high quality, we have explicitly defined what this project is not:

- **Not a runtime library**: This is a content-first project. There is no package API to import.
- **Not a replacement for official docs**: This cookbook complements Microsoft documentation with opinionated, production-ready patterns.
- **No legacy support**: We exclusively focus on the Python v2 programming model and Python 3.11+.
- **Quality over quantity**: We focus on high-impact, well-documented patterns rather than exhaustive variations.

---

## How We Prioritize

1. Community demand and common pain points reported by developers.
2. Production-readiness gaps (auth, observability, deployment) before niche triggers.
3. Stability and longevity of the underlying Azure services and Python SDKs.
4. Completeness of the existing collection to ensure we cover the most important use cases.

Download statistics are not a priority signal on their own. PyPI counts include scheduled and release-triggered CI runs; read them as downloads, not users, and see [CI package downloads and adoption signals](ci-package-downloads.md) for what this repository's automation contributes and what remains uncertain.

The roadmap is a living document and will be updated as the project evolves and we receive more feedback from the community.
