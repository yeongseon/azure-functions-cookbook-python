# pyright: reportMissingImports=false, reportUnknownVariableType=false, reportUnknownMemberType=false, reportUntypedFunctionDecorator=false, reportUnknownParameterType=false, reportAny=false, reportExplicitAny=false, reportUnknownArgumentType=false, reportUntypedBaseClass=false, reportUnusedCallResult=false, reportUnannotatedClassAttribute=false, reportUnusedParameter=false

from __future__ import annotations

import os
from typing import Any

import azure.functions as func
from azure_functions_logging import JsonFormatter, get_logger, setup_logging, with_context
from azure_functions_openapi import openapi
from azure_functions_validation import validate_http
from pydantic import BaseModel, Field

try:
    from azure.core.credentials import AzureKeyCredential
    from azure.core.exceptions import AzureError
    from azure.search.documents import SearchClient
    from azure.search.documents.models import VectorizedQuery
except ImportError:
    AzureKeyCredential = None
    SearchClient = None
    VectorizedQuery = None

    class AzureError(Exception):
        pass


try:
    from openai import AzureOpenAI, OpenAIError
except ImportError:
    AzureOpenAI = None

    class OpenAIError(Exception):
        pass


class PartialConfigurationError(Exception):
    pass


setup_logging(format="json", functions_formatter=JsonFormatter())
logger = get_logger(__name__)
app = func.FunctionApp(http_auth_level=func.AuthLevel.ANONYMOUS)


class VectorSearchRequest(BaseModel):
    query: str = Field(..., min_length=1)
    top_k: int = Field(default=3, ge=1, le=10)


class SearchResult(BaseModel):
    id: str
    title: str
    content: str
    score: float


class VectorSearchResponse(BaseModel):
    query: str
    results: list[SearchResult]


def _json_response(model: BaseModel) -> func.HttpResponse:
    return func.HttpResponse(body=model.model_dump_json(), mimetype="application/json")


def _setting(name: str) -> str:
    return os.getenv(name, "").strip()


def _openai_client() -> Any | None:
    endpoint = _setting("AZURE_OPENAI_ENDPOINT")
    api_key = _setting("AZURE_OPENAI_KEY")
    if AzureOpenAI is None or not endpoint or not api_key:
        return None
    return AzureOpenAI(
        api_key=api_key,
        api_version=os.getenv("AZURE_OPENAI_API_VERSION", "2024-02-01"),
        azure_endpoint=endpoint,
        timeout=30.0,
        max_retries=0,
    )


def _search_client() -> Any | None:
    endpoint = _setting("AI_SEARCH_ENDPOINT")
    api_key = _setting("AI_SEARCH_KEY")
    index_name = _setting("AI_SEARCH_INDEX") or "knowledge-index"
    if SearchClient is None or AzureKeyCredential is None or not endpoint or not api_key:
        return None
    return SearchClient(
        endpoint=endpoint, index_name=index_name, credential=AzureKeyCredential(api_key)
    )


def _vector_search(query: str, top_k: int) -> list[SearchResult]:
    settings = tuple(
        _setting(name)
        for name in (
            "AZURE_OPENAI_ENDPOINT",
            "AZURE_OPENAI_KEY",
            "AI_SEARCH_ENDPOINT",
            "AI_SEARCH_KEY",
        )
    )
    if not any(settings):
        return [
            SearchResult(
                id="doc-1",
                title="Azure Functions overview",
                content="Azure Functions automatically scales based on demand.",
                score=0.92,
            )
        ]
    # Any endpoint without its key (or the reverse), or only one service configured, is a setup
    # mistake: report it instead of quietly serving offline data.
    if not all(settings):
        raise PartialConfigurationError
    openai_client = _openai_client()
    search_client = _search_client()
    if openai_client is None or search_client is None:
        raise PartialConfigurationError

    embedding = openai_client.embeddings.create(
        model=os.getenv("AZURE_OPENAI_EMBEDDING_DEPLOYMENT", "text-embedding-3-small"),
        input=query,
    )
    vector_query = VectorizedQuery(
        vector=embedding.data[0].embedding,
        k_nearest_neighbors=top_k,
        fields="content_vector",
    )
    raw_results = search_client.search(search_text=None, vector_queries=[vector_query], top=top_k)
    results: list[SearchResult] = []
    for item in raw_results:
        results.append(
            SearchResult(
                id=str(item.get("id", "unknown")),
                title=str(item.get("title", "Untitled")),
                content=str(item.get("content", "")),
                score=float(item.get("@search.score", 0.0)),
            )
        )
    return results


@app.route(route="search", methods=["POST"])
@openapi(
    summary="Run embedding vector search",
    description=(
        "Creates an embedding with Azure OpenAI and runs a vector query in Azure AI Search."
    ),
    tags=["ai"],
)
@with_context
@validate_http(body=VectorSearchRequest, response_model=VectorSearchResponse)
def search(
    req: func.HttpRequest, body: VectorSearchRequest, context: func.Context
) -> func.HttpResponse:
    del req
    try:
        results = _vector_search(body.query, body.top_k)
    except PartialConfigurationError:
        logger.error("Vector search is only partly configured")
        return func.HttpResponse(
            "Incomplete configuration: set the endpoint and key for both Azure OpenAI and "
            "Azure AI Search, or leave all four blank to use the offline result",
            status_code=503,
        )
    except (OpenAIError, AzureError):
        logger.error("Vector search provider request failed")
        return func.HttpResponse("Search service unavailable", status_code=502)
    logger.info("Completed vector search", extra={"top_k": body.top_k, "matches": len(results)})
    return _json_response(VectorSearchResponse(query=body.query, results=results))
