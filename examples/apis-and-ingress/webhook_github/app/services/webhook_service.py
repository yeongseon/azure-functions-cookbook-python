from __future__ import annotations

import hashlib
import hmac
import json
from typing import Any

import azure.functions as func


def _json_response(body: object, status_code: int = 200) -> func.HttpResponse:
    return func.HttpResponse(
        body=json.dumps(body),
        status_code=status_code,
        mimetype="application/json",
    )


def _is_signature_valid(signature_header: str | None, payload: bytes, secret: str) -> bool:
    if not signature_header or not signature_header.startswith("sha256="):
        return False

    # hmac.compare_digest's str overload only accepts ASCII; a malformed
    # header (e.g. non-ASCII text after "sha256=") would otherwise raise
    # TypeError instead of being treated as an ordinary invalid signature.
    candidate_digest = signature_header.removeprefix("sha256=")
    if len(candidate_digest) != hashlib.sha256().digest_size * 2 or not candidate_digest.isascii():
        return False

    expected = hmac.new(
        key=secret.encode("utf-8"),
        msg=payload,
        digestmod=hashlib.sha256,
    ).hexdigest()
    return hmac.compare_digest(expected, candidate_digest)


class InvalidPayload(ValueError):
    """A signed payload field does not have the JSON type the handler needs."""


def _field(payload: dict[str, Any], name: str, expected: type) -> Any:
    value = payload.get(name, expected())
    if not isinstance(value, expected):
        kind = "object" if expected is dict else "array"
        raise InvalidPayload(f"Field '{name}' must be a JSON {kind}.")
    return value


def _handle_push(payload: dict[str, Any]) -> dict[str, object]:
    repository = _field(payload, "repository", dict)
    repo_name = str(repository.get("full_name", "unknown"))
    ref = str(payload.get("ref", "unknown"))
    commit_count = len(_field(payload, "commits", list))
    return {
        "event": "push",
        "repository": repo_name,
        "ref": ref,
        "commits": commit_count,
        "message": f"Processed push with {commit_count} commit(s).",
    }


def _handle_pull_request(payload: dict[str, Any]) -> dict[str, object]:
    action = str(payload.get("action", "unknown"))
    pull_request = _field(payload, "pull_request", dict)
    number = pull_request.get("number", payload.get("number", "unknown"))
    title = str(pull_request.get("title", ""))
    return {
        "event": "pull_request",
        "action": action,
        "number": number,
        "title": title,
        "message": f"Processed pull request #{number} ({action}).",
    }


def _handle_issues(payload: dict[str, Any]) -> dict[str, object]:
    action = str(payload.get("action", "unknown"))
    issue = _field(payload, "issue", dict)
    number = issue.get("number", payload.get("number", "unknown"))
    title = str(issue.get("title", ""))
    return {
        "event": "issues",
        "action": action,
        "number": number,
        "title": title,
        "message": f"Processed issue #{number} ({action}).",
    }


def dispatch_event(event_type: str, payload: dict[str, Any]) -> tuple[dict[str, object], int]:
    try:
        return _dispatch(event_type, payload)
    except InvalidPayload as exc:
        return {"error": str(exc)}, 400


def _dispatch(event_type: str, payload: dict[str, Any]) -> tuple[dict[str, object], int]:
    if event_type == "push":
        return _handle_push(payload), 200
    if event_type == "pull_request":
        return _handle_pull_request(payload), 200
    if event_type == "issues":
        return _handle_issues(payload), 200
    return {
        "event": event_type,
        "message": "Event received but no specialized handler is defined.",
    }, 200
