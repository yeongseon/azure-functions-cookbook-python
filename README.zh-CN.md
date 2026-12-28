# Azure Functions Python Cookbook
<!-- translation-snapshot: v0.5.0 2026-11-12 -->
> [!NOTE]
> 本文档是[英文原版](README.md)的翻译，由社区维护。英文原版更新后，译文内容可能会有所滞后。
> 唯一的信息源（Single Source of Truth）是英文 [README.md](README.md)。
>
> 翻译快照：对应英文 README [v0.5.0](https://github.com/yeongseon/azure-functions-cookbook-python/releases/tag/v0.5.0)，最后对齐日期 2026-11-12。此后的更改可能尚未反映；安全/正确性警告请始终以英文 [README.md](README.md) 为准。政策：[CONTRIBUTING](CONTRIBUTING.md#documentation-and-translations)。
>
> 计划触发器冒烟测试：worker-registration 检查会安装固定版本 Python worker 的运行时依赖（`grpcio`、`protobuf`、`python-dateutil`），并通过真实的 `Registry.add_indexed_function()` 注册处理函数。克隆失败、缺少依赖、无法加载注册表或任何测试被跳过都会使作业失败，而不会被视为成功。这项需要网络的检查在定时和手动运行中执行；Durable 冒烟测试只检查导入，不执行真实编排。详见[运维说明](docs/scheduled-trigger-smoke.md)。
>
> 个人智能体 Azurite 持久化检查：运行 `hatch run pytest -m e2e tests/e2e/test_personal_agent_azurite.py --no-cov`。测试会自行启动 Azurite，因此 `azurite` 必须在 `PATH` 中；无法启动时测试会失败，而不是跳过。测试使用唯一容器，重建应用和检查点保存器后确认先前对话仍然存在。这不等于真实 Functions 主机重启或 Azure 云端验证。`recipe.yaml` 的 `verification` 只表示必需的逐配方作业和主机冒烟矩阵实际证明的级别。详见[模式文档](docs/patterns/ai-and-agents/personal-langgraph-agent.md)、[示例 README](examples/ai-and-agents/personal_langgraph_agent/README.md)和[验证级别](DESIGN.md#verification-levels)。

[![Python Version](https://img.shields.io/badge/python-3.11%20%7C%203.12%20%7C%203.13%20%7C%203.14-blue)](https://github.com/yeongseon/azure-functions-cookbook-python)
[![CI](https://github.com/yeongseon/azure-functions-cookbook-python/actions/workflows/ci-smoke.yml/badge.svg)](https://github.com/yeongseon/azure-functions-cookbook-python/actions/workflows/ci-smoke.yml)
[![codecov](https://codecov.io/gh/yeongseon/azure-functions-cookbook-python/branch/main/graph/badge.svg)](https://codecov.io/gh/yeongseon/azure-functions-cookbook-python)
[![pre-commit](https://img.shields.io/badge/pre--commit-enabled-brightgreen?logo=pre-commit)](https://pre-commit.com/)
[![Docs](https://github.com/yeongseon/azure-functions-cookbook-python/actions/workflows/docs.yml/badge.svg)](https://github.com/yeongseon/azure-functions-cookbook-python/actions/workflows/docs.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

其他语言阅读: [한국어](README.ko.md) | [日本語](README.ja.md) | [简体中文](README.zh-CN.md)

用于使用 Python 构建真实生产级 Azure Functions 的实用配方集。

> **支持的 Python 版本：3.11、3.12、3.13、3.14。** 权威范围以 [`pyproject.toml`](pyproject.toml) 中的 `requires-python` 为准。这四个版本在 Azure Functions Python 运行时均已正式发布，请在依赖允许的前提下选择最新版本。运行时支持终止日期请参阅 [Azure Functions 支持的语言](https://learn.microsoft.com/azure/azure-functions/supported-languages)。

> **稳定性与验证。** 本 Cookbook 以 `0.x` 快照形式发布，所用工具包的版本也是 `<1`，因此配方的路由和设置不提供 SemVer 保证。“已验证”仅指配方 `recipe.yaml` 中 `verification` 级别（`docs`、`unit`、`func-host`）所表示的范围；没有任何配方在已部署的 Azure 环境中验证过。详见：[稳定性与兼容性](docs/stability-and-compatibility.md)。

## Why Use It

启动一个新的 Azure Functions 项目通常意味着要拼凑分散的文档、
博客文章和示例代码。本手册提供精心整理、可运行的配方，回答以下问题:

- 针对该场景我应该构建什么?
- 架构应当如何设计?
- 如何从一个可用的基线开始?

## Scope

- Azure Functions Python **v2 编程模型**
- 基于装饰器的 `func.FunctionApp()` 应用
- 带可运行示例的实用配方
- 架构说明与生产注意事项

本仓库以内容为先。它不是一个 CLI 工具。

`main` 是持续演进的开发内容；带标签的 [GitHub Releases](https://github.com/yeongseon/azure-functions-cookbook-python/releases) 是可复现的快照（本 Cookbook 不会发布到 PyPI）。各级 CI 分别验证什么、不验证什么，请参见[版本、快照与验证](docs/snapshots-and-verification.md)。

## Choose Another Option When...

这些配方讲解 Azure Functions Python v2 的模式。在以下情况下，其他选择可能更合适：

- **需要完整的 Web 框架时。** HTTP 配方为每个路由使用一个普通的 `@app.route` 处理函数。如果已有 FastAPI/Starlette 一类的应用，或需要其中间件和路由，请用 [`AsgiFunctionApp`](https://learn.microsoft.com/python/api/azure-functions/azure.functions.asgifunctionapp) 包装 ASGI 应用，或在容器中运行。无论函数超时如何设置，HTTP 触发的函数都必须在 [230 秒](https://learn.microsoft.com/azure/azure-functions/functions-scale#function-app-timeout-duration)内响应。
- **需要精确的数据库变更语义时。** `azure-functions-db`（多个配方使用）包含基于轮询的伪触发器。对于 Azure SQL，内置的 [SQL 触发器](https://learn.microsoft.com/azure/azure-functions/functions-bindings-azure-sql-trigger)基于 SQL 更改跟踪。对于 Cosmos DB，[Cosmos DB 触发器](https://learn.microsoft.com/azure/azure-functions/functions-bindings-cosmosdb-v2-trigger)读取更改源，更改源会发布插入和更新，但不发布删除；Cosmos DB 为其更改源处理器记录了[至少一次（at-least-once）投递](https://learn.microsoft.com/azure/cosmos-db/change-feed-processor)。[Outbox Pattern](examples/reliability/outbox_pattern/) 配方从该更改源中继，并明确说明它不是 exactly-once；如果需要 exactly-once，请让消费者具备幂等性，或选择能提供该语义的平台功能。
- **原生遥测已经足够时。** 应用在 Azure 中运行时，Python `logging` 根记录器的输出已会发送到 Application Insights，Functions 还支持结合 Azure Monitor 使用 [OpenTelemetry](https://learn.microsoft.com/azure/azure-functions/opentelemetry-howto)。除非需要 [Observability Tracing](examples/runtime-and-ops/observability_tracing/) 配方中的关联 ID 约定，否则可以不使用额外的结构化日志层。
- **官方工具已能完成任务时。** 启动项目请先用 [`func init`/`func new`](https://learn.microsoft.com/azure/azure-functions/functions-core-tools-reference#func-init) 或 [`azd init`](https://learn.microsoft.com/azure/developer/azure-developer-cli/reference#azd-init)，诊断已部署的应用请先用门户中的[诊断并解决问题](https://learn.microsoft.com/azure/azure-functions/functions-diagnostics)，然后再考虑 scaffold 和 doctor 配方。
- **LangGraph 智能体超出 Functions 的能力时。** LangGraph 配方运行的是简短的请求/响应图，没有一个演示流式传输；并且 [Personal LangGraph Agent](examples/ai-and-agents/personal_langgraph_agent/) 的持久化 Blob 记忆不保证工具效果恰好执行一次。如果需要超过上述 HTTP 限制的运行时长、流式传输或跨实例的持久执行，可以了解 [LangSmith Deployment](https://docs.langchain.com/langsmith/deployments)（其宣称提供持久执行、实时流式传输和水平扩展），或把智能体托管在 [Azure Container Apps](https://learn.microsoft.com/azure/container-apps/overview) 上。
- **普通的 Functions 配方就够用时。** 许多配方只使用 `azure-functions`（参见[按配方划分的工具包使用情况](docs/toolkit-usage.md)）。如果只需要触发器或绑定模式，请从这些配方开始，只在确有需要时才添加可选的工具包。

## Azure-Native & Functions-First

本指南遵循 **Functions-First、Azure 原生执行模型**：根据实际工作负载特征选择最合适的触发器与绑定，而非将 Functions 简单视为 HTTP Web 框架。

| 工作负载 | 推荐执行模型 | 连接 Azure 服务 | 起始配方 |
| --- | --- | --- | --- |
| **交互式 API** | HTTP 触发器 | 直接 HTTP 端点（API Management 可选） | [Hello HTTP Minimal](examples/apis-and-ingress/hello_http_minimal/) |
| **后台异步作业** | Service Bus / Queue 触发器 | Service Bus / Storage Queue | [Service Bus Worker](examples/messaging-and-pubsub/servicebus_worker/) |
| **同一会话 ID 内 FIFO（不保证全局顺序；重试需要幂等性）** | Service Bus Sessions 触发器 | Service Bus Sessions | [Service Bus Sessions](examples/messaging-and-pubsub/servicebus_sessions/) |
| **文件到达事件** | Event Grid Blob 触发器 | Blob Storage + Event Grid | [Blob Event Grid Trigger](examples/blob-and-file-triggers/blob_eventgrid_trigger/) |
| **数据变更流** | Cosmos DB 触发器 | Cosmos DB Change Feed | [Change Feed Processor](examples/data-and-pipelines/change_feed_processor/) |
| **多步工作流 / 审批** | Durable Functions 编排 | Durable Task Hub | [Durable Hello Sequence](examples/orchestration-and-workflows/durable_hello_sequence/) |
| **AI 助手** | HTTP + LangGraph 适配器 | Azure OpenAI 和 Blob 检查点可选（默认使用本地模拟模型与内存状态） | [Personal LangGraph Agent](examples/ai-and-agents/personal_langgraph_agent/) |
| **RAG** | HTTP | 本地检索桩；Azure AI Search 与 Azure OpenAI 可选 | [RAG Knowledge API](examples/ai-and-agents/rag_knowledge_api/) |

有关完整决策矩阵、绑定与 SDK 对比、以及 5 条引导式学习路径（AI/智能体、事件驱动、数据/文件处理、异步作业、生产加固），请参阅 [Azure-Native Execution Guide](docs/foundations/azure-native-execution.md) 与 [Pattern Chooser](docs/foundations/pattern-chooser.md)。

## Quick Index

跳转到分类: [APIs and Ingress](#apis-and-ingress) · [Scheduled and Background](#scheduled-and-background) · [Blob and File Triggers](#blob-and-file-triggers) · [Async APIs and Jobs](#async-apis-and-jobs) · [Messaging and Pub/Sub](#messaging-and-pubsub) · [Streams and Telemetry](#streams-and-telemetry) · [Data and Pipelines](#data-and-pipelines) · [Orchestration and Workflows](#orchestration-and-workflows) · [Reliability](#reliability) · [Security and Tenancy](#security-and-tenancy) · [Runtime and Ops](#runtime-and-ops) · [Realtime](#realtime) · [AI and Agents](#ai-and-agents) · [Guides](#guides)
想以编程方式搜索？所有配方的机器可读索引
(slug、title、category、example_path、tags) 位于 [`recipes.json`](recipes.json)，
可通过 `python scripts/gen_recipe_index.py` 重新生成。使用 `find_recipe` 助手
按关键字或标签查找配方:

```python
from azure_functions_python_cookbook.recipes import find_recipe

# 在 slug、title、category、description、tags 中进行自由文本搜索
for recipe in find_recipe("durable retry"):
    print(recipe.title, "->", recipe.example_path)

# 按精确标签过滤
durable = find_recipe(tag="durable")
```

---

## Recipes

### APIs and Ingress

| 配方 | 难度 | 说明 |
| --- | --- | --- |
| [APIM Function Backend](examples/apis-and-ingress/apim_function_backend/) | 中级 | 设计为位于 Azure API Management 策略之后（用于认证、限流和缓存）的 HTTP 触发 Azure Functions 后端。 |
| [BFF Facade API](examples/apis-and-ingress/bff_facade_api/) | 中级 | 将多个后端服务调用聚合为单个面向客户端响应的 HTTP Backend-for-Frontend 外观。 |
| [EasyAuth Claims Extraction](examples/apis-and-ingress/auth_easyauth/) | 中级 | 面向 Azure Functions、带基于角色访问控制的 EasyAuth 主体提取。 |
| [Full Stack CRUD API](examples/apis-and-ingress/full_stack_crud_api/) | 高级 | 围绕单个 `items` 资源将 Azure Functions Python DX Toolkit 串联起来的示范性 HTTP API。 |
| [HTTP Auth Levels](examples/apis-and-ingress/http_auth_levels/) | 初级 | 演示匿名、函数密钥和管理员密钥端点的 HTTP 触发示例。 |
| [HTTP Routing Query Body](examples/apis-and-ingress/http_routing_query_body/) | 初级 | 演示路由参数、查询字符串、JSON 主体解析和状态码的 HTTP CRUD 与搜索示例。 |
| [Hello HTTP Minimal](examples/apis-and-ingress/hello_http_minimal/) | 初级 | 返回问候语的最小化 HTTP 触发 Azure Function。 |
| [JWT Bearer Validation](examples/apis-and-ingress/auth_jwt_validation/) | 中级 | 面向 Azure Functions、带基于声明访问控制的 JWT Bearer 令牌校验。 |
| [Multi-Tenant Auth](examples/apis-and-ingress/auth_multitenant/) | 中级 | 面向 Azure Functions、使用租户允许列表的多租户访问控制。 |
| [Scaffold Walkthrough — from afs new to a running HTTP API](examples/apis-and-ingress/scaffold_walkthrough_app/) | 初级 | 本配方是使用默认 `strict` 预设的 **`azure-functions-scaffold` 已提交输出**。用它来准确了解脚手架 CLI 为全新的 Azure Functions Python v2 HTTP 项目生成了什么，并学习推荐的本地开发循环。 |
| [Webhook GitHub](examples/apis-and-ingress/webhook_github/) | 中级 | 带 HMAC-SHA256 签名校验的 GitHub Webhook 接收器示例。 |

### Scheduled and Background

| 配方 | 难度 | 说明 |
| --- | --- | --- |
| [Durable Timer Reminder](examples/scheduled-and-background/durable_timer_reminder/) | 中级 | 等待较长延迟后执行提醒回调活动的 Durable Functions 编排。 |
| [Queue Scheduled Dispatch](examples/scheduled-and-background/queue_scheduled_dispatch/) | 中级 | 将到期工作释放到 Azure Storage Queue 供下游工作者处理的计时器驱动计划调度模式。 |
| [Timer Cron Job](examples/scheduled-and-background/timer_cron_job/) | 初级 | 每 5 分钟运行一次计划维护作业的计时器触发 Azure Function。 |

### Blob and File Triggers

| 配方 | 难度 | 说明 |
| --- | --- | --- |
| [Blob CSV to Table](examples/blob-and-file-triggers/blob_csv_to_table/) | 中级 | 读取上传的 CSV Blob 并将规范化行写入 Azure Table Storage 的 Event Grid 驱动摄取模式。 |
| [Blob Event Grid Trigger](examples/blob-and-file-triggers/blob_eventgrid_trigger/) | 中级 | 为 Event Grid 源通知配置的 Blob 触发 Azure Function。 |
| [Blob Thumbnail Generator](examples/blob-and-file-triggers/blob_thumbnail_generator/) | 中级 | 生成缩略图并将其写入单独输出容器的 Event Grid 驱动 Blob 处理器。 |
| [Blob Upload Processor](examples/blob-and-file-triggers/blob_upload_processor/) | 中级 | 处理从 `uploads/{name}` 上传文件的 Blob 触发 Azure Function。 |

### Async APIs and Jobs

| 配方 | 难度 | 说明 |
| --- | --- | --- |
| [Async HTTP 202 Polling](examples/async-apis-and-jobs/async_http_polling/) | 中级 | 返回 `202 Accepted` 和用于客户端轮询的 `statusQueryGetUri` 的 HTTP 触发 Durable Functions 示例。 |
| [Callback Completion](examples/async-apis-and-jobs/callback_completion/) | 中级 | 在 `/api/tasks` 接受工作并在后台处理完成时发送 HTTP 回调的 HTTP + Queue 示例。 |
| [Queue-Backed Job](examples/async-apis-and-jobs/queue_backed_job/) | 中级 | 接受作业、返回 `202 Accepted` 并轮询已存储状态记录的 HTTP + Storage Queue 配方。 |

### Messaging and Pub/Sub

| 配方 | 难度 | 说明 |
| --- | --- | --- |
| [Claim Check Pattern](examples/messaging-and-pubsub/claim_check_pattern/) | 高级 | 将负载存储在 Blob Storage 中、仅通过队列传递引用的大消息模式。 |
| [Event Grid Domain Events](examples/messaging-and-pubsub/eventgrid_domain_events/) | 中级 | 将自定义订单域事件发布到 Event Grid 自定义主题的 HTTP 触发 Azure Function，以及记录由此产生事件的 Event Grid 触发订阅者。 |
| [Event Grid Event Router](examples/messaging-and-pubsub/eventgrid_router/) | 中级 | 使用事件类型和主题过滤器将事件路由到不同处理器的 Event Grid 触发 Azure Function。 |
| [Queue Consumer](examples/messaging-and-pubsub/queue_consumer/) | 初级 | 解析并处理任务消息的队列触发 Azure Function。 |
| [Queue Producer](examples/messaging-and-pubsub/queue_producer/) | 初级 | 校验 JSON 并将任务入队到 Storage Queue 的 HTTP 触发 Azure Function。 |
| [Service Bus DLQ Replay](examples/messaging-and-pubsub/servicebus_dlq_replay/) | 高级 | 在检查与修复后，将死信 Service Bus 队列消息重放回主队列。 |
| [Service Bus Sessions](examples/messaging-and-pubsub/servicebus_sessions/) | 高级 | 演示使用 Azure Service Bus 会话进行有序消息处理的 Azure Functions 示例。 |
| [Service Bus Topic Fan-out](examples/messaging-and-pubsub/servicebus_topic_fanout/) | 中级 | 演示使用三个独立订阅处理器进行 Service Bus 主题扇出的 Azure Functions 示例。 |
| [Service Bus Worker](examples/messaging-and-pubsub/servicebus_worker/) | 中级 | 用于可靠后台工作消费的 Service Bus 队列触发 Azure Function。 |

### Streams and Telemetry

| 配方 | 难度 | 说明 |
| --- | --- | --- |
| [Event Hub Batch Window](examples/streams-and-telemetry/eventhub_batch_window/) | 中级 | 处理批处理窗口并记录聚合遥测总计的 Event Hub 触发 Azure Function。 |
| [Event Hub Checkpoint Replay](examples/streams-and-telemetry/eventhub_checkpoint_replay/) | 高级 | 演示带偏移量跟踪和幂等处理的重放感知 Event Hub 消费的 Azure Functions 示例。 |
| [Event Hub Consumer](examples/streams-and-telemetry/eventhub_consumer/) | 中级 | 用于近实时遥测流处理的 Event Hub 触发 Azure Function。 |

### Data and Pipelines

| 配方 | 难度 | 说明 |
| --- | --- | --- |
| [CQRS Read Projection](examples/data-and-pipelines/cqrs_read_projection/) | 高级 | 面向 Azure Functions Python 的 CQRS 示例，其中: |
| [Change Feed Processor](examples/data-and-pipelines/change_feed_processor/) | 中级 | 用于下游同步的 Cosmos DB 更改源触发 Azure Function。 |
| [DB Input and Output Bindings](examples/data-and-pipelines/db_input_output/) | 中级 | 演示 `azure-functions-db-python` 的输入/输出绑定与 SQLAlchemy 支持的存储结合，并与 `azure-functions-validation-python` 和 `azure-functions-openapi-python` 一起使用。 |
| [ETL Enrichment](examples/data-and-pipelines/etl_enrichment/) | 中级 | 读取原始 JSON 客户记录、用查找数据加以丰富并将丰富后的行写入数据库的 Blob 触发 ETL 示例。 |
| [File Processing Pipeline](examples/data-and-pipelines/file_processing_pipeline/) | 中级 | 校验上传的 CSV 或 JSON 文件、转换记录并将处理结果持久化到数据库的 Blob 触发 Azure Function。 |
| [SQLAlchemy REST Pagination](examples/data-and-pipelines/sqlalchemy_rest_pagination/) | 中级 | 组合以下内容的 HTTP API 示例: |

### Orchestration and Workflows

| 配方 | 难度 | 说明 |
| --- | --- | --- |
| [Async Job Lifecycle](examples/orchestration-and-workflows/async_job_lifecycle/) | 高级 | 用于完整异步作业生命周期管理（创建、状态、取消和清除）的 Durable Functions 配方。 |
| [Durable Determinism Gotchas](examples/orchestration-and-workflows/durable_determinism_gotchas/) | 高级 | 演示确定性编码模式的 Durable Functions 编排器。 |
| [Durable Entity Counter](examples/orchestration-and-workflows/durable_entity_counter/) | 中级 | 管理计数器状态的 Durable Entity 示例。 |
| [Durable Fan-Out Fan-In](examples/orchestration-and-workflows/durable_fan_out_fan_in/) | 中级 | 使用并行活动的 Durable Functions 扇出/扇入编排。 |
| [Durable Hello Sequence](examples/orchestration-and-workflows/durable_hello_sequence/) | 初级 | 按顺序链接活动的 Durable Functions 编排器。 |
| [Durable Human Interaction](examples/orchestration-and-workflows/durable_human_interaction/) | 中级 | 带超时等待外部审批事件的 Durable Functions 工作流。 |
| [Durable Retry Pattern](examples/orchestration-and-workflows/durable_retry_pattern/) | 中级 | 重试不稳定活动的 Durable Functions 编排。 |
| [Durable Singleton Monitor](examples/orchestration-and-workflows/durable_singleton_monitor/) | 高级 | 持续轮询外部依赖并在发生变化时发出告警的 Durable Functions 单例编排。 |
| [Durable Unit Testing](examples/orchestration-and-workflows/durable_unit_testing/) | 中级 | 聚焦基于模拟的编排器单元测试的 Durable Functions 示例。 |
| [Saga Compensation](examples/orchestration-and-workflows/saga_compensation/) | 高级 | 在失败时补偿先前已完成步骤的 Durable Functions Saga 编排。 |
| [Sub-Orchestration](examples/orchestration-and-workflows/sub_orchestration/) | 高级 | 将工作委派给两个子编排器的 Durable Functions 父编排。 |

### Reliability

| 配方 | 难度 | 说明 |
| --- | --- | --- |
| [Circuit Breaker](examples/reliability/circuit_breaker/) | 中级 | 本配方展示了使用简单的内存熔断器保护下游 API 的 HTTP 触发 Azure Function。 |
| [Outbox Pattern](examples/reliability/outbox_pattern/) | 高级 | 面向 Azure Functions Python 的事务性发件箱示例，其中: |
| [Poison Message Handling](examples/reliability/poison_message_handling/) | 中级 | 让重复失败自动移动到毒消息队列、随后记录失败负载以便运维跟进的队列触发 Azure Functions 配方。 |
| [Rate Limiting / Throttle](examples/reliability/rate_limiting/) | 中级 | 本配方展示了使用内存令牌桶对请求进行限流、并在本地桶为空时返回 `429 Too Many Requests` 的 HTTP 触发 Azure Function。 |
| [Retry and Idempotency](examples/reliability/retry_and_idempotency/) | 中级 | 本配方展示了两个相关的弹性模式: |

### Security and Tenancy

| 配方 | 难度 | 说明 |
| --- | --- | --- |
| [Managed Identity Service Bus](examples/security-and-tenancy/managed_identity_servicebus/) | 高级 | 本配方展示了使用 `connection="ServiceBusConnection"` 的 Service Bus 队列触发器。 |
| [Managed Identity Storage](examples/security-and-tenancy/managed_identity_storage/) | 高级 | 本配方展示了使用 `connection="StorageConnection"` 的 Azure Storage Queue 触发器。该设置可由连接字符串或托管标识设置来支撑。 |
| [Secretless Key Vault](examples/security-and-tenancy/secretless_keyvault/) | 中级 | 从由 Azure Key Vault 引用填充的环境变量中读取机密的 HTTP 触发 Azure Function。该函数仅使用标准环境访问和 `azure_functions_logging`。 |
| [Tenant Isolation](examples/security-and-tenancy/tenant_isolation/) | 高级 | 从 Bearer 令牌声明(仅在受信任网关之后才使用 `X-Tenant-ID`)解析租户上下文、随后使用 `azure-functions-db-python` 查询特定租户数据库的 HTTP 配方。 |

### Runtime and Ops

| 配方 | 难度 | 说明 |
| --- | --- | --- |
| [Blueprint Modular App](examples/runtime-and-ops/blueprint_modular_app/) | 中级 | 本配方演示了使用 `func.Blueprint` 的模块化 Azure Functions 应用。 |
| [Cold Start Mitigation](examples/runtime-and-ops/cold_start_mitigation/) | 中级 | 本配方演示了 Azure Functions Python 的实用冷启动缓解: |
| [Concurrency Tuning](examples/runtime-and-ops/concurrency_tuning/) | 高级 | 本配方演示了主机级动态并发: |
| [Doctor Diagnostics Endpoint](examples/runtime-and-ops/doctor_diagnostics_endpoint/) | 中级 | 将 [`azure-functions-doctor`](https://github.com/yeongseon/azure-functions-doctor-python) 诊断作为经过身份验证的 HTTP 端点公开，使运维人员无需进入容器即可在部署后查询部署健康状况。 |
| [Observability Tracing](examples/runtime-and-ops/observability_tracing/) | 中级 | 演示关联 ID 传播、结构化日志和适配 Application Insights 的跟踪上下文的 HTTP 触发跟踪配方。 |
| [Output Binding vs SDK](examples/runtime-and-ops/output_binding_vs_sdk/) | 中级 | 本配方比较了发送同一队列消息的两种方式: |
| [host.json Tuning](examples/runtime-and-ops/host_json_tuning/) | 高级 | 本配方聚焦于使用计时器触发器加上丰富配置的 `host.json` 进行主机级调优。 |

### Realtime

| 配方 | 难度 | 说明 |
| --- | --- | --- |
| [WebSocket Proxy](examples/realtime/websocket_proxy/) | 高级 | 为 Azure Web PubSub 协商客户端令牌并转发发布请求的 Azure Functions 前门。 |

### AI and Agents

| 配方 | 难度 | 说明 |
| --- | --- | --- |
| [AI Image Generation](examples/ai-and-agents/ai_image_generation/) | 中级 | 向 Azure OpenAI 图像生成发送提示并返回生成图像 URL 的 HTTP 触发示例。 |
| [Azure OpenAI Direct Chat](examples/ai-and-agents/openai_direct_chat/) | 初级 | 使用 `openai` Python SDK 向 Azure OpenAI 发送一条消息的最小化 HTTP 触发 Azure Functions 示例。 |
| [Durable AI Pipeline](examples/ai-and-agents/durable_ai_pipeline/) | 高级 | 编排嵌入、向量搜索和答案生成三个 AI 步骤的 Durable Functions 示例。 |
| [Embedding Vector Search](examples/ai-and-agents/embedding_vector_search/) | 高级 | 创建 Azure OpenAI 嵌入并使用其对 Azure AI Search 运行向量查询的 HTTP 触发示例。 |
| [LangGraph Agent](examples/ai-and-agents/langgraph_agent/) | 中级 | 演示 `azure-functions-langgraph-python` 适配器与 `azure-functions-logging-python`、`azure-functions-validation-python` 和 `azure-functions-openapi-python` 的结合。 |
| [LangGraph RAG Agent](examples/ai-and-agents/langgraph_rag_agent/) | 高级 | 本示例展示了如何组合: |
| [Langgraph Tool Use](examples/ai-and-agents/langgraph_tool_use/) | 高级 | 在推理节点与可调用工具之间路由的、基于 azure-functions-langgraph 的工具使用 LangGraph 智能体。 |
| [Personal LangGraph Agent](examples/ai-and-agents/personal_langgraph_agent/) | 高级 | 构建具有确定性本地模式、Azure OpenAI 和重启后仍可保留的 Blob 记忆的工具调用个人笔记智能体。 |
| [MCP Server Example](examples/ai-and-agents/mcp_server_example/) | 高级 | 本示例使用标准 HTTP 触发器和 JSON-RPC 2.0 消息在 Azure Functions 上托管一个手动的 Model Context Protocol (MCP) 服务器。 |
| [RAG Knowledge API](examples/ai-and-agents/rag_knowledge_api/) | 高级 | 演示使用 Azure AI Search 和 Azure OpenAI，并结合 `azure-functions-validation-python`、`azure-functions-openapi-python` 和 `azure-functions-logging-python` 的最小化 RAG API。 |
| [Streaming AI Response](examples/ai-and-agents/streaming_ai_response/) | 中级 | 将 Azure OpenAI 流式聊天补全转换为 Server-Sent Events 的 HTTP 触发示例。 |

### Guides

| 配方 | 难度 | 说明 |
| --- | --- | --- |
| [Local Run and Direct Invoke](examples/guides/local_run_and_direct_invoke/) | 初级 | 本示例展示了 Azure Functions Python 应用的两种本地测试工作流: |

_82 个配方。_

每个模式页面位于 `docs/patterns/` 下，并在 `examples/` 中有对应的可运行项目。

## Running Examples

每个配方都可使用 Azure Functions Core Tools 在本地运行。大多数触发器可用
[Azurite](https://learn.microsoft.com/azure/storage/common/storage-use-azurite) 模拟；
少数需要真实的云服务或 API 密钥。下表按分类列出外部
依赖以及在没有实时服务的情况下如何运行。

<details>
<summary><strong>Local emulation cheat sheet</strong> — 各分类的外部依赖及本地运行方式</summary>

| 分类 | 外部服务 | 本地运行方式 |
| --- | --- | --- |
| APIs and Ingress | 无（纯 HTTP） | `func start` — 无需模拟器 |
| Scheduled and Background | Storage（计时器/队列状态） | Azurite (`AzureWebJobsStorage=UseDevelopmentStorage=true`) |
| Blob and File Triggers | Azure Storage / Event Grid | Blob 用 Azurite；Event Grid 触发器需要真实订阅或重放的负载 |
| Async APIs and Jobs | Storage Queue | Azurite |
| Messaging and Pub/Sub | Service Bus / Event Grid / Storage Queue | Storage Queue 用 Azurite；Service Bus 和 Event Grid 需要真实命名空间 |
| Streams and Telemetry | Event Hubs | 真实的 Event Hubs 命名空间（无本地模拟器） |
| Data and Pipelines | Cosmos DB / SQL / Storage | DB 配方用 Azurite 或 SQLite；Cosmos 更改源需要真实账户 |
| Orchestration and Workflows | Durable Functions（Storage） | Azurite（Durable 任务中心） |
| Reliability | Storage Queue | Azurite |
| Security and Tenancy | Managed Identity / Key Vault / Service Bus | 本地开发使用连接字符串；标识路径需要 Azure |
| Runtime and Ops | 无 / Storage | `func start`；部分使用 Azurite |
| Realtime | Web PubSub / SignalR | 真实的 Web PubSub 服务 |
| AI and Agents | Azure OpenAI / Azure AI Search | 默认针对本地桩运行；为真实服务设置端点/密钥环境变量 |
| Guides | 无 | `func start` |

</details>

每个示例的 `README.md` 都记录了其特定的 `local.settings.json` 值。
AI 示例附带本地回退桩，因此无需凭据即可运行 — 请参阅
每个配方的 README，了解切换到真实服务的环境变量。

有关包含按线程记忆和可选 Blob 持久化的累积式 model → tool → model 演练，请参阅
[Personal LangGraph Agent](docs/patterns/ai-and-agents/personal-langgraph-agent.md)。
其显式假模型模式无需凭据；真实模式会清晰失败，而不会回退。

[MCP 配方](examples/ai-and-agents/mcp_server_example/) 接受 `initialize` 之后的
`notifications/initialized` 通知，并返回正文为空的 HTTP 202 响应。
工具输入按模式验证；计算器使用有界 AST 算术，不使用 `eval`
（支持的运算符和限制请参阅该示例）。

### Test tiers

测试按 pytest 标记分离，因此默认可运行快速层级，
并显式选择更重的层级:

- **unit**（默认） — `make test`；无外部服务，无模拟器。
- **smoke** — `hatch run smoke`；针对不可模拟触发器的模块导入检查。
- **e2e** — `hatch run e2e`；需要 Azurite 和运行中的 `func` 主机。

## Repository Layout

```text
docs/              已发布文档
  patterns/        精选的模式文档
examples/          按分类组织的可运行示例项目
  apis-and-ingress/
  scheduled-and-background/
  blob-and-file-triggers/
  async-apis-and-jobs/
  messaging-and-pubsub/
  streams-and-telemetry/
  data-and-pipelines/
  orchestration-and-workflows/
  reliability/
  security-and-tenancy/
  runtime-and-ops/
  realtime/
  ai-and-agents/
  guides/
```

## Development

```bash
git clone https://github.com/yeongseon/azure-functions-cookbook-python.git
cd azure-functions-cookbook-python
make install
make check-all
make docs
```

提交 PR 前，请对修改过的 Python 文件运行 `ruff format --check <修改过的-Python-文件>`。
如需修复，可运行 `ruff format <修改过的-Python-文件>`。`make format-check` 不修改文件，
只检查 `src` 和 `tests`。CI 也会检查这两个目录，并在独立步骤中报告 PR 修改过的
Python 文件的格式问题。

## Documentation

请在任务下评论以申请分配。维护者确认负责人，未经协调不得创建重复 PR。
带有 `good first issue` 或 `help wanted` 标签，或已分配给外部贡献者的议题，
均为人类贡献者保留，除非维护者明确授权处理该特定议题。
请参阅[贡献者保留议题指南](CONTRIBUTING.md#contributor-reserved-issues)。

兼容性变更分类遵循 [CONTRIBUTING.md 的统一规则](CONTRIBUTING.md#breaking-change-classification)。
只有在不兼容地改变受支持的调用、配置或输出契约时，才使用标题中的 `!` 或最终 squash 提交中的
`BREAKING CHANGE:`。安全加固或内部重构本身并不意味着破坏兼容性。生成应用的变化应评估重新生成
项目的用户所受影响；契约不确定时先验证行为。相关 PR 应说明旧行为、新行为、影响范围和迁移方式。
PR 标题检查只验证语法，正文中的标题本身不能保证最终提交带有破坏性变更标记。

请按照 [AGENTS.md](AGENTS.md#pull-request-writing)，用 `Summary`、`Changes`、
`Validation` 和 `Related Issues` 简洁地说明 PR。只记录实际执行的检查及其结果，
不要把待完成的 CI 写成已通过。保留重要的兼容性、安全影响和未解决的问题，
省略智能体执行日志和空白审查字段。高风险变更应按照
[审查证据政策](docs/review-evidence-policy.md)，记录被审查的提交、问题处理情况和
明确的维护者批准。这些写作规则不会放宽必需的 CI 或发布保护措施。

- 产品需求: `PRD.md`
- 设计原则: `DESIGN.md`
- 贡献指南: `CONTRIBUTING.md`
- AI 与智能体学习路径: [`docs/patterns/ai-and-agents/learning-path.md`](docs/patterns/ai-and-agents/learning-path.md)
- 兼容性证据（声明、已安装、主机测试的组合及 CI 运行引用）: [`docs/compatibility.md`](docs/compatibility.md)

## Ecosystem

本手册是 **Azure Functions Python DX Toolkit** 的 **dogfood（自用验证）** — 每个示例都是在贴近生产的场景中使用工具包库的真实可运行 Azure Function。如果某个库在手册中可用，那么它在真实环境中也可用。

**Status** 列反映了每个包当前在本仓库中的使用情况: **Dogfooded**（被真实示例导入并运行）、**Experimental**（已宣传但尚未被任何示例使用）或 **Planned**（已跟踪集成但尚未开始）。计数为导入该包的示例项目数量，但对于 CLI 工具（例如脚手架生成器），计数反映的是由 CLI 生成或驱动的示例数量，而非直接导入。

| 包 | 作用 | Status |
|---------|------|--------|
| [azure-functions-openapi-python](https://github.com/yeongseon/azure-functions-openapi-python) | OpenAPI 规范生成与 Swagger UI | Dogfooded ([28 个示例](https://github.com/search?q=repo%3Ayeongseon%2Fazure-functions-cookbook-python+azure_functions_openapi+path%3Aexamples&type=code)) |
| [azure-functions-validation-python](https://github.com/yeongseon/azure-functions-validation-python) | 请求/响应校验与序列化 | Dogfooded ([26 个示例，其中 1 个由 CLI 生成](https://github.com/search?q=repo%3Ayeongseon%2Fazure-functions-cookbook-python+azure_functions_validation+path%3Aexamples&type=code)) |
| [azure-functions-logging-python](https://github.com/yeongseon/azure-functions-logging-python) | 结构化日志与可观测性 | Dogfooded ([45 个示例](https://github.com/search?q=repo%3Ayeongseon%2Fazure-functions-cookbook-python+azure_functions_logging+path%3Aexamples&type=code)) |
| [azure-functions-db-python](https://github.com/yeongseon/azure-functions-db-python) | 基于 SQLAlchemy 的 DB 集成助手（基于轮询的伪触发器，输入/输出/客户端注入） | Dogfooded ([9 个示例](https://github.com/search?q=repo%3Ayeongseon%2Fazure-functions-cookbook-python+azure_functions_db+path%3Aexamples&type=code)) |
| [azure-functions-langgraph-python](https://github.com/yeongseon/azure-functions-langgraph-python) | 面向 Azure Functions 的 LangGraph 部署适配器 | Dogfooded ([4 个示例](https://github.com/search?q=repo%3Ayeongseon%2Fazure-functions-cookbook-python+azure_functions_langgraph+path%3Aexamples&type=code)) |
| [azure-functions-scaffold-python](https://github.com/yeongseon/azure-functions-scaffold-python) | 项目脚手架 CLI | Dogfooded ([1 个示例，CLI 生成](examples/apis-and-ingress/scaffold_walkthrough_app/)) |
| [azure-functions-doctor-python](https://github.com/yeongseon/azure-functions-doctor-python) | 部署前诊断 CLI | Dogfooded ([2 个示例，其中 1 个由 CLI 生成](https://github.com/search?q=repo%3Ayeongseon%2Fazure-functions-cookbook-python+azure_functions_doctor+path%3Aexamples&type=code)) |
| **azure-functions-cookbook-python** *(本仓库)* | 面向整个工具包的 dogfood 示例 | 82 个示例 |

## For AI Coding Assistants

本仓库在根目录中包含 `llms.txt` 和 `llms-full.txt` — 针对 LLM 上下文窗口优化的快速参考和完整参考。在 AI 辅助编码环境中处理这些配方时，可用它们获得更好的上下文。

## Disclaimer

本项目是一个独立的社区项目，与 Microsoft 无关，
也未获得 Microsoft 的认可或维护。

Azure 和 Azure Functions 是 Microsoft Corporation 的商标。

## License

MIT
