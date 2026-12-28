# Azure Functions Python Cookbook
<!-- translation-snapshot: v0.5.0 2026-11-12 -->
> [!NOTE]
> このドキュメントは[英語の原文](README.md)の翻訳であり、コミュニティが管理しています。
> 英語の原文が更新された後は、内容が少し遅れることがあります。
> 唯一の情報源（Single Source of Truth）は英語の [README.md](README.md) です。
>
> 翻訳スナップショット: 英語 README [v0.5.0](https://github.com/yeongseon/azure-functions-cookbook-python/releases/tag/v0.5.0) 時点（最終整合日 2026-11-12）。それ以降の変更は反映されていない場合があります。セキュリティ／正確性に関する警告は必ず英語の [README.md](README.md) を確認してください。ポリシー: [CONTRIBUTING](CONTRIBUTING.md#documentation-and-translations)。
>
> スケジュールされたトリガースモーク: worker-registration 検査は固定された Python worker の実行時依存関係（`grpcio`、`protobuf`、`python-dateutil`）をインストールし、実際の `Registry.add_indexed_function()` でハンドラーを登録します。クローン失敗、依存関係の不足、レジストリの読み込み失敗、スキップされたテストは成功扱いにせず、ジョブを失敗させます。このネットワーク依存の検査は定期実行と手動実行で行われ、Durable スモークは実際のオーケストレーション実行ではなくインポート検査です。詳細は[運用メモ](docs/scheduled-trigger-smoke.md)を参照してください。
>
> パーソナルエージェントの Azurite 永続化検査: `hatch run pytest -m e2e tests/e2e/test_personal_agent_azurite.py --no-cov` を実行してください。テストが Azurite を起動するため、`azurite` が `PATH` に必要です。起動できなければスキップせず失敗します。一意のコンテナーでアプリとチェックポインターを再作成し、以前の会話が残ることを確認します。実際の Functions ホスト再起動や Azure クラウドの検証ではありません。`recipe.yaml` の `verification` は必須のレシピ別ジョブとホストスモーク行列が実証するレベルだけを示します。詳細: [パターン文書](docs/patterns/ai-and-agents/personal-langgraph-agent.md)、[サンプル README](examples/ai-and-agents/personal_langgraph_agent/README.md)、[検証レベル](DESIGN.md#verification-levels)。

[![Python Version](https://img.shields.io/badge/python-3.11%20%7C%203.12%20%7C%203.13%20%7C%203.14-blue)](https://github.com/yeongseon/azure-functions-cookbook-python)
[![CI](https://github.com/yeongseon/azure-functions-cookbook-python/actions/workflows/ci-smoke.yml/badge.svg)](https://github.com/yeongseon/azure-functions-cookbook-python/actions/workflows/ci-smoke.yml)
[![codecov](https://codecov.io/gh/yeongseon/azure-functions-cookbook-python/branch/main/graph/badge.svg)](https://codecov.io/gh/yeongseon/azure-functions-cookbook-python)
[![pre-commit](https://img.shields.io/badge/pre--commit-enabled-brightgreen?logo=pre-commit)](https://pre-commit.com/)
[![Docs](https://github.com/yeongseon/azure-functions-cookbook-python/actions/workflows/docs.yml/badge.svg)](https://github.com/yeongseon/azure-functions-cookbook-python/actions/workflows/docs.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

他の言語で読む: [한국어](README.ko.md) | [日本語](README.ja.md) | [简体中文](README.zh-CN.md)

Python で実運用レベルの Azure Functions を構築するための実践的なレシピ集です。

> **サポート対象の Python: 3.11、3.12、3.13、3.14。** 正式な範囲は [`pyproject.toml`](pyproject.toml) の `requires-python` です。4 つのバージョンはいずれも Azure Functions Python ランタイムで一般提供されているため、依存関係が許す範囲で最も新しいバージョンを選んでください。ランタイムのサポート終了日は [Azure Functions のサポート対象言語](https://learn.microsoft.com/azure/azure-functions/supported-languages) を参照してください。

> **安定性と検証。** このクックブックは `0.x` スナップショットとしてリリースされ、使用するツールキットのパッケージも `<1` であるため、レシピのルートや設定に SemVer の保証はありません。「検証済み」は `recipe.yaml` の `verification` レベル（`docs`、`unit`、`func-host`）が示す範囲のみを意味し、デプロイ済みの Azure 環境で検証されたレシピはありません。詳細: [安定性と互換性](docs/stability-and-compatibility.md)。

## Why Use It

新しい Azure Functions プロジェクトを始めるには、散在するドキュメント、
ブログ記事、サンプルコードをつなぎ合わせる必要があることがよくあります。このクックブックは、次の問いに答える、キュレーションされた実行可能なレシピを提供します:

- このシナリオでは何を作るべきか?
- アーキテクチャはどう構成すべきか?
- 動作するベースラインからどう始めるか?

## Scope

- Azure Functions Python **v2 プログラミングモデル**
- デコレーターベースの `func.FunctionApp()` アプリケーション
- 実行可能な例を備えた実践的なレシピ
- アーキテクチャの説明と本番向けの注意点

このリポジトリはコンテンツ中心です。CLI ツールではありません。

`main` は進行中の開発コンテンツであり、タグ付きの [GitHub Releases](https://github.com/yeongseon/azure-functions-cookbook-python/releases) は再現可能なスナップショットです（このクックブックは PyPI には公開されていません）。各 CI レベルが何を検証し、何を検証しないかについては、[バージョン、スナップショット、検証](docs/snapshots-and-verification.md) を参照してください。

## Choose Another Option When...

これらのレシピは Azure Functions Python v2 のパターンを扱います。次の場合は別の選択肢のほうが適しています。

- **本格的な Web フレームワークが必要なとき。** HTTP レシピはルートごとに通常の `@app.route` ハンドラーを 1 つ使います。既存の FastAPI/Starlette 系アプリがある場合や、そのミドルウェアとルーティングが必要な場合は、ASGI アプリを [`AsgiFunctionApp`](https://learn.microsoft.com/python/api/azure-functions/azure.functions.asgifunctionapp) でラップするか、コンテナーで実行してください。HTTP トリガーの関数は、関数のタイムアウト設定にかかわらず [230 秒](https://learn.microsoft.com/azure/azure-functions/functions-scale#function-app-timeout-duration)以内に応答する必要があります。
- **厳密なデータベース変更のセマンティクスが必要なとき。** `azure-functions-db`（複数のレシピで使用）にはポーリングベースの疑似トリガーが含まれます。Azure SQL には、SQL 変更追跡に基づく組み込みの [SQL トリガー](https://learn.microsoft.com/azure/azure-functions/functions-bindings-azure-sql-trigger)があります。Cosmos DB では、[Cosmos DB トリガー](https://learn.microsoft.com/azure/azure-functions/functions-bindings-cosmosdb-v2-trigger)が変更フィードを読み取ります。変更フィードは挿入と更新を公開しますが削除は公開せず、Cosmos DB は変更フィードプロセッサについて[少なくとも 1 回（at-least-once）の配信](https://learn.microsoft.com/azure/cosmos-db/change-feed-processor)を文書化しています。[Outbox Pattern](examples/reliability/outbox_pattern/) レシピはこの変更フィードからリレーし、exactly-once ではないと明記しています。exactly-once が必要な場合は、コンシューマーを冪等にするか、それを提供するプラットフォーム機能を選んでください。
- **組み込みのテレメトリで十分なとき。** Azure で実行されるアプリでは、Python の `logging` ルートロガーが既に Application Insights に送られ、Functions は Azure Monitor と組み合わせた [OpenTelemetry](https://learn.microsoft.com/azure/azure-functions/opentelemetry-howto) もサポートします。[Observability Tracing](examples/runtime-and-ops/observability_tracing/) レシピの相関 ID の規約が不要なら、追加の構造化ログ層は省略できます。
- **公式ツールで足りるとき。** プロジェクトの開始には [`func init`/`func new`](https://learn.microsoft.com/azure/azure-functions/functions-core-tools-reference#func-init) または [`azd init`](https://learn.microsoft.com/azure/developer/azure-developer-cli/reference#azd-init)、デプロイ済みアプリの診断にはポータルの[問題の診断と解決](https://learn.microsoft.com/azure/azure-functions/functions-diagnostics)を先に使い、その後で scaffold や doctor のレシピを検討してください。
- **LangGraph エージェントが Functions の範囲を超えるとき。** LangGraph レシピは短いリクエスト/レスポンスのグラフを実行し、ストリーミングを示すものはありません。また、[Personal LangGraph Agent](examples/ai-and-agents/personal_langgraph_agent/) の永続 Blob メモリはツール効果の exactly-once を保証しません。上記の HTTP 制限より長い実行、ストリーミング、インスタンスをまたぐ耐久実行が必要な場合は、[LangSmith Deployment](https://docs.langchain.com/langsmith/deployments)（耐久実行、リアルタイムストリーミング、水平スケーリングをうたっています）を検討するか、[Azure Container Apps](https://learn.microsoft.com/azure/container-apps/overview) でエージェントをホストしてください。
- **通常の Functions レシピで十分なとき。** 多くのレシピは `azure-functions` だけを使います（[レシピ別ツールキット利用状況](docs/toolkit-usage.md)を参照）。トリガーやバインディングのパターンだけが必要なら、そうしたレシピから始め、実際に必要になったときだけ任意のツールキットパッケージを追加してください。

## Azure-Native & Functions-First

このクックブックは **Functions-First、Azure-Native な実行モデル** に従っています。Functions を単なる HTTP Web フレームワークとして扱うのではなく、ワークロードの特性に最も適したトリガーとバインディングを選択してください。

| ワークロード | 推奨モデル | 連携 Azure サービス | 開始レシピ |
| --- | --- | --- | --- |
| **インタラクティブ API** | HTTP トリガー | 直接 HTTP エンドポイント（API Management は任意） | [Hello HTTP Minimal](examples/apis-and-ingress/hello_http_minimal/) |
| **バックグラウンド処理** | Service Bus / Queue トリガー | Service Bus / Storage Queue | [Service Bus Worker](examples/messaging-and-pubsub/servicebus_worker/) |
| **同一セッション ID 内の FIFO（全体の順序は保証しない。再試行には冪等性が必要）** | Service Bus Sessions トリガー | Service Bus Sessions | [Service Bus Sessions](examples/messaging-and-pubsub/servicebus_sessions/) |
| **ファイル到着イベント** | Event Grid Blob トリガー | Blob Storage + Event Grid | [Blob Event Grid Trigger](examples/blob-and-file-triggers/blob_eventgrid_trigger/) |
| **データ変更ストリーム** | Cosmos DB トリガー | Cosmos DB Change Feed | [Change Feed Processor](examples/data-and-pipelines/change_feed_processor/) |
| **ワークフロー / 承認** | Durable Functions オーケストレーション | Durable Task Hub | [Durable Hello Sequence](examples/orchestration-and-workflows/durable_hello_sequence/) |
| **AI アシスタント** | HTTP + LangGraph アダプター | Azure OpenAI と Blob チェックポイントは任意（既定はローカルの疑似モデルとメモリ内状態） | [Personal LangGraph Agent](examples/ai-and-agents/personal_langgraph_agent/) |
| **RAG** | HTTP | ローカル検索スタブ。Azure AI Search と Azure OpenAI は任意 | [RAG Knowledge API](examples/ai-and-agents/rag_knowledge_api/) |

完全な決定マトリクス、バインディング vs SDK の比較、5つのガイド付き学習パス (AI/エージェント、イベント駆動、データ/ファイル処理、非同期ジョブ、本番運用) については、[Azure-Native Execution Guide](docs/foundations/azure-native-execution.md) および [Pattern Chooser](docs/foundations/pattern-chooser.md) を参照してください。

## Quick Index

カテゴリへ移動: [APIs and Ingress](#apis-and-ingress) · [Scheduled and Background](#scheduled-and-background) · [Blob and File Triggers](#blob-and-file-triggers) · [Async APIs and Jobs](#async-apis-and-jobs) · [Messaging and Pub/Sub](#messaging-and-pubsub) · [Streams and Telemetry](#streams-and-telemetry) · [Data and Pipelines](#data-and-pipelines) · [Orchestration and Workflows](#orchestration-and-workflows) · [Reliability](#reliability) · [Security and Tenancy](#security-and-tenancy) · [Runtime and Ops](#runtime-and-ops) · [Realtime](#realtime) · [AI and Agents](#ai-and-agents) · [Guides](#guides)
プログラムで検索したいですか？すべてのレシピの機械可読インデックス
(slug, title, category, example_path, tags) が [`recipes.json`](recipes.json) にあり、
`python scripts/gen_recipe_index.py` で再生成できます。`find_recipe` ヘルパーで
キーワードやタグからレシピを検索できます:

```python
from azure_functions_python_cookbook.recipes import find_recipe

# slug・title・category・description・tags を横断する自由テキスト検索
for recipe in find_recipe("durable retry"):
    print(recipe.title, "->", recipe.example_path)

# 正確なタグでフィルタリング
durable = find_recipe(tag="durable")
```

---

## Recipes

### APIs and Ingress

| レシピ | 難易度 | 説明 |
| --- | --- | --- |
| [APIM Function Backend](examples/apis-and-ingress/apim_function_backend/) | 中級 | 認証、レート制限、キャッシュのために Azure API Management ポリシーの背後に配置するよう設計された HTTP トリガー Azure Functions バックエンド。 |
| [BFF Facade API](examples/apis-and-ingress/bff_facade_api/) | 中級 | 複数のバックエンドサービス呼び出しを 1 つのクライアント向けレスポンスに集約する HTTP Backend-for-Frontend ファサード。 |
| [EasyAuth Claims Extraction](examples/apis-and-ingress/auth_easyauth/) | 中級 | Azure Functions 向けのロールベースアクセス制御を備えた EasyAuth プリンシパル抽出。 |
| [Full Stack CRUD API](examples/apis-and-ingress/full_stack_crud_api/) | 上級 | 単一の `items` リソースを中心に Azure Functions Python DX Toolkit を連携させるショーケース HTTP API。 |
| [HTTP Auth Levels](examples/apis-and-ingress/http_auth_levels/) | 初級 | 匿名、関数キー、管理者キーのエンドポイントを示す HTTP トリガーの例。 |
| [HTTP Routing Query Body](examples/apis-and-ingress/http_routing_query_body/) | 初級 | ルートパラメーター、クエリ文字列、JSON ボディ解析、ステータスコードを示す HTTP CRUD および検索の例。 |
| [Hello HTTP Minimal](examples/apis-and-ingress/hello_http_minimal/) | 初級 | 挨拶を返す最小限の HTTP トリガー Azure Function。 |
| [JWT Bearer Validation](examples/apis-and-ingress/auth_jwt_validation/) | 中級 | Azure Functions 向けのクレームベースアクセス制御を備えた JWT Bearer トークン検証。 |
| [Multi-Tenant Auth](examples/apis-and-ingress/auth_multitenant/) | 中級 | Azure Functions 向けのテナント許可リストを使用したマルチテナントアクセス制御。 |
| [Scaffold Walkthrough — from afs new to a running HTTP API](examples/apis-and-ingress/scaffold_walkthrough_app/) | 初級 | このレシピは、デフォルトの `strict` プリセットを使用した **`azure-functions-scaffold` のコミット済み出力**です。スキャフォールド CLI が新しい Azure Functions Python v2 HTTP プロジェクトに対して正確に何を生成するかを確認し、推奨のローカル開発ループを学ぶために使用してください。 |
| [Webhook GitHub](examples/apis-and-ingress/webhook_github/) | 中級 | HMAC-SHA256 署名検証を備えた GitHub Webhook レシーバーの例。 |

### Scheduled and Background

| レシピ | 難易度 | 説明 |
| --- | --- | --- |
| [Durable Timer Reminder](examples/scheduled-and-background/durable_timer_reminder/) | 中級 | 長い遅延を待った後にリマインダーのコールバックアクティビティを実行する Durable Functions オーケストレーション。 |
| [Queue Scheduled Dispatch](examples/scheduled-and-background/queue_scheduled_dispatch/) | 中級 | 期限が来た作業を下流ワーカー向けに Azure Storage Queue へ放出するタイマー駆動のスケジュール済みディスパッチパターン。 |
| [Timer Cron Job](examples/scheduled-and-background/timer_cron_job/) | 初級 | 5 分ごとにスケジュールされたメンテナンスジョブを実行するタイマートリガー Azure Function。 |

### Blob and File Triggers

| レシピ | 難易度 | 説明 |
| --- | --- | --- |
| [Blob CSV to Table](examples/blob-and-file-triggers/blob_csv_to_table/) | 中級 | アップロードされた CSV Blob を読み取り、正規化された行を Azure Table Storage に書き込む Event Grid 駆動の取り込みパターン。 |
| [Blob Event Grid Trigger](examples/blob-and-file-triggers/blob_eventgrid_trigger/) | 中級 | Event Grid ソース通知向けに構成された Blob トリガー Azure Function。 |
| [Blob Thumbnail Generator](examples/blob-and-file-triggers/blob_thumbnail_generator/) | 中級 | サムネイルを生成して別の出力コンテナーに書き込む Event Grid 駆動の Blob プロセッサー。 |
| [Blob Upload Processor](examples/blob-and-file-triggers/blob_upload_processor/) | 中級 | `uploads/{name}` からアップロードされたファイルを処理する Blob トリガー Azure Function。 |

### Async APIs and Jobs

| レシピ | 難易度 | 説明 |
| --- | --- | --- |
| [Async HTTP 202 Polling](examples/async-apis-and-jobs/async_http_polling/) | 中級 | `202 Accepted` とクライアントポーリング用の `statusQueryGetUri` を返す HTTP トリガー Durable Functions の例。 |
| [Callback Completion](examples/async-apis-and-jobs/callback_completion/) | 中級 | `/api/tasks` で作業を受け付け、バックグラウンド処理が完了すると HTTP コールバックを送信する HTTP + Queue の例。 |
| [Queue-Backed Job](examples/async-apis-and-jobs/queue_backed_job/) | 中級 | ジョブを受け付けて `202 Accepted` を返し、保存された状態レコードをポーリングする HTTP + Storage Queue レシピ。 |

### Messaging and Pub/Sub

| レシピ | 難易度 | 説明 |
| --- | --- | --- |
| [Claim Check Pattern](examples/messaging-and-pubsub/claim_check_pattern/) | 上級 | ペイロードを Blob Storage に保存し、キューには参照のみを渡す大容量メッセージパターン。 |
| [Event Grid Domain Events](examples/messaging-and-pubsub/eventgrid_domain_events/) | 中級 | カスタム注文ドメインイベントを Event Grid カスタムトピックに発行する HTTP トリガー Azure Function と、その結果のイベントをログ記録する Event Grid トリガーのサブスクライバー。 |
| [Event Grid Event Router](examples/messaging-and-pubsub/eventgrid_router/) | 中級 | イベントの種類とサブジェクトのフィルターを使用してイベントを異なるハンドラーにルーティングする Event Grid トリガー Azure Function。 |
| [Queue Consumer](examples/messaging-and-pubsub/queue_consumer/) | 初級 | タスクメッセージを解析して処理するキュートリガー Azure Function。 |
| [Queue Producer](examples/messaging-and-pubsub/queue_producer/) | 初級 | JSON を検証し、タスクを Storage Queue にキューイングする HTTP トリガー Azure Function。 |
| [Service Bus DLQ Replay](examples/messaging-and-pubsub/servicebus_dlq_replay/) | 上級 | 検査と修正の後、デッドレター化された Service Bus キューメッセージをメインキューへ再送。 |
| [Service Bus Sessions](examples/messaging-and-pubsub/servicebus_sessions/) | 上級 | Azure Service Bus セッションを使用した順序付きメッセージ処理を示す Azure Functions の例。 |
| [Service Bus Topic Fan-out](examples/messaging-and-pubsub/servicebus_topic_fanout/) | 中級 | 3 つの独立したサブスクリプションハンドラーによる Service Bus トピックのファンアウトを示す Azure Functions の例。 |
| [Service Bus Worker](examples/messaging-and-pubsub/servicebus_worker/) | 中級 | 信頼性の高いバックグラウンド作業の消費のための Service Bus キュートリガー Azure Function。 |

### Streams and Telemetry

| レシピ | 難易度 | 説明 |
| --- | --- | --- |
| [Event Hub Batch Window](examples/streams-and-telemetry/eventhub_batch_window/) | 中級 | バッチウィンドウを処理し、集計テレメトリの合計をログ記録する Event Hub トリガー Azure Function。 |
| [Event Hub Checkpoint Replay](examples/streams-and-telemetry/eventhub_checkpoint_replay/) | 上級 | オフセット追跡と冪等処理によるリプレイ対応の Event Hub 消費を示す Azure Functions の例。 |
| [Event Hub Consumer](examples/streams-and-telemetry/eventhub_consumer/) | 中級 | ほぼリアルタイムのテレメトリストリーム処理のための Event Hub トリガー Azure Function。 |

### Data and Pipelines

| レシピ | 難易度 | 説明 |
| --- | --- | --- |
| [CQRS Read Projection](examples/data-and-pipelines/cqrs_read_projection/) | 上級 | 次のような Azure Functions Python 向け CQRS サンプル: |
| [Change Feed Processor](examples/data-and-pipelines/change_feed_processor/) | 中級 | 下流同期のための Cosmos DB 変更フィードトリガー Azure Function。 |
| [DB Input and Output Bindings](examples/data-and-pipelines/db_input_output/) | 中級 | SQLAlchemy を基盤としたストレージと組み合わせた `azure-functions-db-python` の入出力バインディングを、`azure-functions-validation-python` および `azure-functions-openapi-python` とともに示します。 |
| [ETL Enrichment](examples/data-and-pipelines/etl_enrichment/) | 中級 | 生の JSON 顧客レコードを読み取り、ルックアップデータで拡充し、拡充された行をデータベースに書き込む Blob トリガー ETL の例。 |
| [File Processing Pipeline](examples/data-and-pipelines/file_processing_pipeline/) | 中級 | アップロードされた CSV または JSON ファイルを検証し、レコードを変換して、処理結果をデータベースに永続化する Blob トリガー Azure Function。 |
| [SQLAlchemy REST Pagination](examples/data-and-pipelines/sqlalchemy_rest_pagination/) | 中級 | 次を組み合わせた HTTP API の例: |

### Orchestration and Workflows

| レシピ | 難易度 | 説明 |
| --- | --- | --- |
| [Async Job Lifecycle](examples/orchestration-and-workflows/async_job_lifecycle/) | 上級 | 作成、状態、キャンセル、パージを含む完全な非同期ジョブライフサイクル管理のための Durable Functions レシピ。 |
| [Durable Determinism Gotchas](examples/orchestration-and-workflows/durable_determinism_gotchas/) | 上級 | 決定論的なコーディングパターンを示す Durable Functions オーケストレーター。 |
| [Durable Entity Counter](examples/orchestration-and-workflows/durable_entity_counter/) | 中級 | カウンター状態を管理する Durable Entity の例。 |
| [Durable Fan-Out Fan-In](examples/orchestration-and-workflows/durable_fan_out_fan_in/) | 中級 | 並列アクティビティを使用した Durable Functions のファンアウト/ファンインオーケストレーション。 |
| [Durable Hello Sequence](examples/orchestration-and-workflows/durable_hello_sequence/) | 初級 | アクティビティを順番に連結する Durable Functions オーケストレーター。 |
| [Durable Human Interaction](examples/orchestration-and-workflows/durable_human_interaction/) | 中級 | タイムアウト付きで外部承認イベントを待つ Durable Functions ワークフロー。 |
| [Durable Retry Pattern](examples/orchestration-and-workflows/durable_retry_pattern/) | 中級 | 不安定なアクティビティを再試行する Durable Functions オーケストレーション。 |
| [Durable Singleton Monitor](examples/orchestration-and-workflows/durable_singleton_monitor/) | 上級 | 外部依存を継続的にポーリングし、変更時にアラートを発する Durable Functions シングルトンオーケストレーション。 |
| [Durable Unit Testing](examples/orchestration-and-workflows/durable_unit_testing/) | 中級 | モックベースのオーケストレーター単体テストに焦点を当てた Durable Functions サンプル。 |
| [Saga Compensation](examples/orchestration-and-workflows/saga_compensation/) | 上級 | 失敗時に以前完了したステップを補償する Durable Functions のサガオーケストレーション。 |
| [Sub-Orchestration](examples/orchestration-and-workflows/sub_orchestration/) | 上級 | 2 つの子サブオーケストレーターに作業を委任する Durable Functions の親オーケストレーション。 |

### Reliability

| レシピ | 難易度 | 説明 |
| --- | --- | --- |
| [Circuit Breaker](examples/reliability/circuit_breaker/) | 中級 | このレシピは、シンプルなインメモリのサーキットブレーカーで下流 API を保護する HTTP トリガー Azure Function を示します。 |
| [Outbox Pattern](examples/reliability/outbox_pattern/) | 上級 | 次のような Azure Functions Python 向けのトランザクショナルアウトボックスサンプル: |
| [Poison Message Handling](examples/reliability/poison_message_handling/) | 中級 | 繰り返される失敗が自動的にポイズンキューへ移動するようにし、失敗したペイロードをログ記録して運用者のフォローアップを支援するキュートリガー Azure Functions レシピ。 |
| [Rate Limiting / Throttle](examples/reliability/rate_limiting/) | 中級 | このレシピは、インメモリのトークンバケットを使用してリクエストをスロットリングし、ローカルバケットが空のときに `429 Too Many Requests` を返す HTTP トリガー Azure Function を示します。 |
| [Retry and Idempotency](examples/reliability/retry_and_idempotency/) | 中級 | このレシピは、関連する 2 つの回復性パターンを示します: |

### Security and Tenancy

| レシピ | 難易度 | 説明 |
| --- | --- | --- |
| [Managed Identity Service Bus](examples/security-and-tenancy/managed_identity_servicebus/) | 上級 | このレシピは、`connection="ServiceBusConnection"` を使用する Service Bus キュートリガーを示します。 |
| [Managed Identity Storage](examples/security-and-tenancy/managed_identity_storage/) | 上級 | このレシピは、`connection="StorageConnection"` を使用する Azure Storage Queue トリガーを示します。その設定は接続文字列またはマネージド ID 設定のいずれかで裏付けることができます。 |
| [Secretless Key Vault](examples/security-and-tenancy/secretless_keyvault/) | 中級 | Azure Key Vault 参照によって設定された環境変数からシークレットを読み取る HTTP トリガー Azure Function。この関数は標準的な環境アクセスと `azure_functions_logging` のみを使用します。 |
| [Tenant Isolation](examples/security-and-tenancy/tenant_isolation/) | 上級 | Bearer トークンのクレーム(`X-Tenant-ID` は信頼できるゲートウェイの背後でのみ)からテナントコンテキストを解決し、`azure-functions-db-python` でテナント固有のデータベースをクエリする HTTP レシピ。 |

### Runtime and Ops

| レシピ | 難易度 | 説明 |
| --- | --- | --- |
| [Blueprint Modular App](examples/runtime-and-ops/blueprint_modular_app/) | 中級 | このレシピは、`func.Blueprint` を使用したモジュラー Azure Functions アプリを示します。 |
| [Cold Start Mitigation](examples/runtime-and-ops/cold_start_mitigation/) | 中級 | このレシピは、Azure Functions Python の実践的なコールドスタート緩和を示します: |
| [Concurrency Tuning](examples/runtime-and-ops/concurrency_tuning/) | 上級 | このレシピは、ホストレベルの動的同時実行を示します: |
| [Doctor Diagnostics Endpoint](examples/runtime-and-ops/doctor_diagnostics_endpoint/) | 中級 | [`azure-functions-doctor`](https://github.com/yeongseon/azure-functions-doctor-python) の診断を認証済み HTTP エンドポイントとして公開し、運用者がコンテナーにシェルインすることなくデプロイ後のデプロイ状態をクエリできるようにします。 |
| [Observability Tracing](examples/runtime-and-ops/observability_tracing/) | 中級 | 相関 ID の伝播、構造化ログ、Application Insights に適したトレースコンテキストを示す HTTP トリガーのトレースレシピ。 |
| [Output Binding vs SDK](examples/runtime-and-ops/output_binding_vs_sdk/) | 中級 | このレシピは、同じキューメッセージを送信する 2 つの方法を比較します: |
| [host.json Tuning](examples/runtime-and-ops/host_json_tuning/) | 上級 | このレシピは、タイマートリガーと豊富に構成された `host.json` を使用したホストレベルのチューニングに焦点を当てます。 |

### Realtime

| レシピ | 難易度 | 説明 |
| --- | --- | --- |
| [WebSocket Proxy](examples/realtime/websocket_proxy/) | 上級 | クライアントトークンをネゴシエートし、発行リクエストを転送する Azure Web PubSub 向けの Azure Functions フロントドア。 |

### AI and Agents

| レシピ | 難易度 | 説明 |
| --- | --- | --- |
| [AI Image Generation](examples/ai-and-agents/ai_image_generation/) | 中級 | Azure OpenAI の画像生成にプロンプトを送信し、生成された画像 URL を返す HTTP トリガーサンプル。 |
| [Azure OpenAI Direct Chat](examples/ai-and-agents/openai_direct_chat/) | 初級 | `openai` Python SDK で Azure OpenAI に 1 つのメッセージを送信する最小限の HTTP トリガー Azure Functions サンプル。 |
| [Durable AI Pipeline](examples/ai-and-agents/durable_ai_pipeline/) | 上級 | 埋め込み、ベクトル検索、回答生成の 3 つの AI ステップをオーケストレーションする Durable Functions サンプル。 |
| [Embedding Vector Search](examples/ai-and-agents/embedding_vector_search/) | 上級 | Azure OpenAI の埋め込みを作成し、それを使用して Azure AI Search に対してベクトルクエリを実行する HTTP トリガーサンプル。 |
| [LangGraph Agent](examples/ai-and-agents/langgraph_agent/) | 中級 | `azure-functions-langgraph-python` アダプターを `azure-functions-logging-python`、`azure-functions-validation-python`、`azure-functions-openapi-python` とともに示します。 |
| [LangGraph RAG Agent](examples/ai-and-agents/langgraph_rag_agent/) | 上級 | この例は、次を組み合わせる方法を示します: |
| [Langgraph Tool Use](examples/ai-and-agents/langgraph_tool_use/) | 上級 | 推論ノードと呼び出し可能なツールの間をルーティングする azure-functions-langgraph によるツール使用 LangGraph エージェント。 |
| [Personal LangGraph Agent](examples/ai-and-agents/personal_langgraph_agent/) | 上級 | 決定論的ローカルモード、Azure OpenAI、再起動後も保持される Blob メモリを備えた、ツール呼び出し型の個人ノートエージェントを構築します。 |
| [MCP Server Example](examples/ai-and-agents/mcp_server_example/) | 上級 | この例は、標準的な HTTP トリガーと JSON-RPC 2.0 メッセージを使用して、Azure Functions 上で手動の Model Context Protocol (MCP) サーバーをホストします。 |
| [RAG Knowledge API](examples/ai-and-agents/rag_knowledge_api/) | 上級 | Azure AI Search と Azure OpenAI を使用し、`azure-functions-validation-python`、`azure-functions-openapi-python`、`azure-functions-logging-python` を組み合わせた最小限の RAG API を示します。 |
| [Streaming AI Response](examples/ai-and-agents/streaming_ai_response/) | 中級 | Azure OpenAI のストリーミングチャット補完を Server-Sent Events に変換する HTTP トリガーサンプル。 |

### Guides

| レシピ | 難易度 | 説明 |
| --- | --- | --- |
| [Local Run and Direct Invoke](examples/guides/local_run_and_direct_invoke/) | 初級 | この例は、Azure Functions Python アプリ向けの 2 つのローカルテストワークフローを示します: |

_82 レシピ。_

各パターンページは `docs/patterns/` の下にあり、`examples/` に対応する実行可能なプロジェクトがあります。

## Running Examples

すべてのレシピは Azure Functions Core Tools でローカルに実行できます。ほとんどのトリガーは
[Azurite](https://learn.microsoft.com/azure/storage/common/storage-use-azurite) でエミュレートでき、
一部は実際のクラウドサービスや API キーが必要です。以下の表は、カテゴリごとの外部
依存とライブサービスなしで実行する方法を示します。

<details>
<summary><strong>Local emulation cheat sheet</strong> — カテゴリごとの外部依存とローカル実行方法</summary>

| カテゴリ | 外部サービス | ローカル実行方法 |
| --- | --- | --- |
| APIs and Ingress | なし(プレーン HTTP) | `func start` — エミュレーター不要 |
| Scheduled and Background | Storage(タイマー/キュー状態) | Azurite (`AzureWebJobsStorage=UseDevelopmentStorage=true`) |
| Blob and File Triggers | Azure Storage / Event Grid | Blob は Azurite; Event Grid トリガーは実際のサブスクリプションまたは再生されたペイロードが必要 |
| Async APIs and Jobs | Storage Queue | Azurite |
| Messaging and Pub/Sub | Service Bus / Event Grid / Storage Queue | Storage Queue は Azurite; Service Bus と Event Grid は実際の名前空間が必要 |
| Streams and Telemetry | Event Hubs | 実際の Event Hubs 名前空間(ローカルエミュレーターなし) |
| Data and Pipelines | Cosmos DB / SQL / Storage | DB レシピは Azurite または SQLite; Cosmos の変更フィードは実際のアカウントが必要 |
| Orchestration and Workflows | Durable Functions(Storage) | Azurite(Durable タスクハブ) |
| Reliability | Storage Queue | Azurite |
| Security and Tenancy | Managed Identity / Key Vault / Service Bus | ローカル開発は接続文字列を使用; ID パスは Azure が必要 |
| Runtime and Ops | なし / Storage | `func start`; 一部は Azurite を使用 |
| Realtime | Web PubSub / SignalR | 実際の Web PubSub サービス |
| AI and Agents | Azure OpenAI / Azure AI Search | 既定ではローカルスタブに対して実行; 実サービスにはエンドポイント/キーの環境変数を設定 |
| Guides | なし | `func start` |

</details>

各例の `README.md` は、その例に固有の `local.settings.json` の値を文書化しています。
AI の例は、資格情報なしで実行できるローカルフォールバックスタブを同梱しています — 実際の
サービスを有効にする環境変数については、各レシピの README を参照してください。

スレッドごとのメモリとオプションの Blob 永続化を含む累積的な model → tool → model の手順は、
[Personal LangGraph Agent](docs/patterns/ai-and-agents/personal-langgraph-agent.md) を参照してください。
明示的なフェイクモードは資格情報不要で、実モードはフォールバックせず明確に失敗します。

[MCP レシピ](examples/ai-and-agents/mcp_server_example/) は `initialize` の後の
`notifications/initialized` を受け付け、本文のない HTTP 202 を返します。
ツール入力はスキーマで検証され、電卓は `eval` を使わず、制限付きの AST 算術を
使用します（対応する演算子と上限はレシピを参照）。

### Test tiers

テストは pytest マーカーで分離されているため、既定で高速なティアを実行し、
より重いティアは明示的に選択できます:

- **unit**(既定) — `make test`; 外部サービスなし、エミュレーターなし。
- **smoke** — `hatch run smoke`; エミュレート不可能なトリガーのモジュールインポートチェック。
- **e2e** — `hatch run e2e`; Azurite と実行中の `func` ホストが必要。

## Repository Layout

```text
docs/              公開ドキュメント
  patterns/        キュレーションされたパターンドキュメント
examples/          カテゴリ別に整理された実行可能な例のプロジェクト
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

PR を作成する前に、変更した Python ファイルで `ruff format --check <変更した-Python-ファイル>` を実行してください。
必要なら `ruff format <変更した-Python-ファイル>` で修正できます。`make format-check` は
ファイルを変更せずに `src` と `tests` を検査します。CI もこれらを検査し、
別のステップで PR で変更した Python ファイルのフォーマット違反を報告します。

## Documentation

タスクにコメントして担当の割り当てを依頼してください。メンテナーが担当者を確定し、
事前の調整なしに重複する PR を開いてはいけません。`good first issue` または `help wanted`
ラベルが付いたイシューや外部コントリビューターに割り当てられたイシューは、メンテナーが
その特定のイシューを明示的に許可しない限り、人間のコントリビューター向けに予約されています。
[コントリビューター向け予約イシューの案内](CONTRIBUTING.md#contributor-reserved-issues)を参照してください。

互換性変更の分類は [CONTRIBUTING.md の共通ルール](CONTRIBUTING.md#breaking-change-classification)に
従います。サポート対象の呼び出し・設定・出力の契約を非互換に変更するときだけ、タイトルの `!`
または最終 squash コミットの `BREAKING CHANGE:` を使ってください。セキュリティ強化や内部
リファクタリングだけで破壊的変更とはなりません。生成アプリの変更は再生成する利用者への影響を
確認し、契約が不明なら先に動作を検証します。該当 PR には旧動作、新動作、影響範囲と移行方法を
記録してください。PR タイトル検査は構文だけを確認し、本文の見出しだけではリリースの印は保証されません。

PR の説明は [AGENTS.md](AGENTS.md#pull-request-writing) に従い、`Summary`、`Changes`、
`Validation`、`Related Issues` で簡潔にまとめてください。実行した検査と結果を記録し、
保留中の CI を成功済みと記載しないでください。重要な互換性・セキュリティへの影響や
未解決事項は残し、エージェントの実行記録や空のレビュー項目は省きます。高リスクの変更は
[レビュー証拠ポリシー](docs/review-evidence-policy.md) に従い、評価したコミット、
指摘への対応、明示的なメンテナー承認を記録してください。必須 CI やリリースの保護は変わりません。

- 製品要件: `PRD.md`
- 設計原則: `DESIGN.md`
- コントリビューションガイド: `CONTRIBUTING.md`
- AI & エージェント学習パス: [`docs/patterns/ai-and-agents/learning-path.md`](docs/patterns/ai-and-agents/learning-path.md)
- 互換性の根拠（宣言済み・インストール済み・ホストテスト済みの組み合わせと CI 実行の参照）: [`docs/compatibility.md`](docs/compatibility.md)

## Ecosystem

このクックブックは **Azure Functions Python DX Toolkit** の **ドッグフード**です — すべての例は、本番に近いシナリオでツールキットライブラリを使用する実際に実行可能な Azure Function です。ライブラリがクックブックで動作すれば、実環境でも動作します。

**Status** 列は、各パッケージがこのリポジトリで現在どのように活用されているかを示します: **Dogfooded**(実際の例でインポートされ実行される)、**Experimental**(紹介されているがまだどの例でも活用されていない)、**Planned**(統合が追跡されているがまだ開始されていない)。件数は、そのパッケージをインポートする例プロジェクトの数であり、CLI ツール(例: スキャフォールドジェネレーター)の場合は直接インポートではなく、CLI によって生成または駆動される例の数を反映します。

| パッケージ | 役割 | Status |
|---------|------|--------|
| [azure-functions-openapi-python](https://github.com/yeongseon/azure-functions-openapi-python) | OpenAPI スペック生成と Swagger UI | Dogfooded ([28 例](https://github.com/search?q=repo%3Ayeongseon%2Fazure-functions-cookbook-python+azure_functions_openapi+path%3Aexamples&type=code)) |
| [azure-functions-validation-python](https://github.com/yeongseon/azure-functions-validation-python) | リクエスト/レスポンスの検証とシリアライズ | Dogfooded ([26 例、うち 1 件は CLI 生成](https://github.com/search?q=repo%3Ayeongseon%2Fazure-functions-cookbook-python+azure_functions_validation+path%3Aexamples&type=code)) |
| [azure-functions-logging-python](https://github.com/yeongseon/azure-functions-logging-python) | 構造化ロギングと可観測性 | Dogfooded ([45 例](https://github.com/search?q=repo%3Ayeongseon%2Fazure-functions-cookbook-python+azure_functions_logging+path%3Aexamples&type=code)) |
| [azure-functions-db-python](https://github.com/yeongseon/azure-functions-db-python) | SQLAlchemy を活用した DB 統合ヘルパー(ポーリングベースの疑似トリガー、入力/出力/クライアント注入) | Dogfooded ([9 例](https://github.com/search?q=repo%3Ayeongseon%2Fazure-functions-cookbook-python+azure_functions_db+path%3Aexamples&type=code)) |
| [azure-functions-langgraph-python](https://github.com/yeongseon/azure-functions-langgraph-python) | Azure Functions 向け LangGraph デプロイアダプター | Dogfooded ([4 例](https://github.com/search?q=repo%3Ayeongseon%2Fazure-functions-cookbook-python+azure_functions_langgraph+path%3Aexamples&type=code)) |
| [azure-functions-scaffold-python](https://github.com/yeongseon/azure-functions-scaffold-python) | プロジェクトスキャフォールディング CLI | Dogfooded ([1 例、CLI 生成](examples/apis-and-ingress/scaffold_walkthrough_app/)) |
| [azure-functions-doctor-python](https://github.com/yeongseon/azure-functions-doctor-python) | デプロイ前診断 CLI | Dogfooded ([2 例、うち 1 件は CLI 生成](https://github.com/search?q=repo%3Ayeongseon%2Fazure-functions-cookbook-python+azure_functions_doctor+path%3Aexamples&type=code)) |
| **azure-functions-cookbook-python** *(このリポジトリ)* | 全ツールキットのドッグフード例 | 82 例 |

## For AI Coding Assistants

このリポジトリには、ルートディレクトリに `llms.txt` と `llms-full.txt` が含まれています — LLM のコンテキストウィンドウ向けに最適化されたクイックリファレンスと完全リファレンスです。AI 支援コーディング環境でこれらのレシピを扱う際に、より良いコンテキストのために使用してください。

## Disclaimer

このプロジェクトは独立したコミュニティプロジェクトであり、Microsoft と提携、
承認、または Microsoft によって維持されているものではありません。

Azure および Azure Functions は Microsoft Corporation の商標です。

## License

MIT
