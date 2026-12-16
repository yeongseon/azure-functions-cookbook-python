# AI & Agents

Use this category for LLM-backed endpoints, tool surfaces, and agent runtimes hosted on Azure Functions. These recipes focus on integrating model workflows with serverless execution, stateful memory, and event-driven architectures.

!!! tip "Guided Progression"
    New to building agents on Azure Functions? Follow the **[Azure-Native AI & Agent Learning Path](./learning-path.md)** to see how to progress from simple HTTP completions to stateful LangGraph agents, persistent Blob checkpoints, RAG, Service Bus event ingestion, and Durable approval workflows.

## Progression Roadmap

```mermaid
flowchart LR
    S1[1. Direct Chat] --> S2[2. LangGraph Agent]
    S2 --> S3[3. Persistent Memory]
    S3 --> S4[4. Grounded RAG]
    S4 --> S5[5. Event-Driven Agent]
    S5 --> S6[6. Durable Workflow]
    S6 --> S7[7. Production Hardening]
```

## Category map

```mermaid
flowchart LR
    Client[Client / Caller] -->|HTTP / Queue request| Fn[Azure Function]
    Fn --> Model[LLM / Azure OpenAI]
    Fn --> Tools[Tools & retrieval]
    Model --> Fn
    Tools --> Fn
    Fn -->|response / event| Client
```

## Recipe Catalog

| Recipe | Trigger | Difficulty | Focus |
| --- | --- | --- | --- |
| **[AI & Agent Learning Path](./learning-path.md)** | Overview | Guide | 7-stage architectural progression from direct chat to Durable agents |
| [Personal LangGraph Agent](./personal-langgraph-agent.md) | HTTP + LangGraphApp | Advanced | Integrated assistant with tools, deterministic tests, and persistent Blob memory |
| [Service Bus LangGraph Agent](./servicebus-langgraph-agent.md) | Service Bus + LangGraphApp | Advanced | Event-driven agent runs with message-to-thread mapping and idempotent results |
| [Azure OpenAI Direct Chat](./openai-direct-chat.md) | HTTP + Azure OpenAI SDK | Beginner | Minimal direct chat completions endpoint |
| [LangGraph Agent](./langgraph-agent.md) | HTTP + agent graph runtime | Advanced | Compiled StateGraph mounted via azure-functions-langgraph |
| [Langgraph Tool Use](./langgraph-tool-use.md) | HTTP + LangGraph tool routing | Advanced | Tool calling with schema validation and error recovery |
| [RAG Knowledge API](./rag-knowledge-api.md) | HTTP + local retrieval stub | Advanced | Knowledge ingestion and question-answering API shape with optional Azure AI Search and OpenAI extension points |
| [LangGraph RAG Agent](./langgraph-rag-agent.md) | HTTP + LangGraph + Search | Advanced | LangGraph agent equipped with an AI Search retrieval tool |
| [Durable AI Pipeline](./durable-ai-pipeline.md) | HTTP + Durable Functions | Advanced | Multi-step LLM batch processing and pipeline orchestration |
| [Streaming AI Response](./streaming-ai-response.md) | HTTP + SSE streaming | Intermediate | Buffered SSE response over Server-Sent Events |
| [Embedding Vector Search](./embedding-vector-search.md) | HTTP + Azure OpenAI + AI Search | Advanced | Vector embedding generation and cosine similarity search |
| **[Azure RAG Path](./azure-rag-path.md)** | Overview | Guide | How Blob events, ingestion, Azure AI Search and an agent compose end to end |
| [Blob RAG Ingestion](./blob-rag-ingestion.md) | Blob (Event Grid) + Azure OpenAI + AI Search | Advanced | Event-driven chunking, embedding and indexing with idempotent chunk ids |
| [AI Image Generation](./ai-image-generation.md) | HTTP + DALL-E 3 | Intermediate | Image generation via Azure OpenAI DALL-E 3 returning image URLs |
| [MCP Server Example](./mcp-server-example.md) | HTTP + Model Context Protocol | Intermediate | Exposing Function tools via standard MCP interfaces |
