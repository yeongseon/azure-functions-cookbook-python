"""Contract tests for tools/release_verify.py and .github/workflows/release-verify.yml (#550)."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re

import pytest
import yaml

from tools import release_verify as rv

pytestmark = pytest.mark.repo_infra

PKG = "azure-functions-validation"
WHEEL = "azure_functions_validation-0.18.0-py3-none-any.whl"
SHA = "a" * 40
WORKFLOW = Path(__file__).resolve().parents[1] / ".github" / "workflows" / "release-verify.yml"


def _artifact(tmp_path: Path) -> tuple[Path, dict[str, str]]:
    (tmp_path / WHEEL).write_bytes(b"wheel-bytes")
    (tmp_path / "pkg-0.18.0.tar.gz").write_bytes(b"sdist-bytes")
    hashes = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in tmp_path.iterdir()}
    return tmp_path, hashes


def _candidate(**overrides: str) -> dict[str, str]:
    base = {
        "package": PKG,
        "version": "0.18.0",
        "mode": "candidate",
        "request_id": "request-0001",
        "candidate_artifact": "dist",
        "candidate_hashes": json.dumps({WHEEL: "b" * 64}),
        "candidate_source_sha": SHA,
        "producer_run_id": "",
        "producer_repository": "",
    }
    return {**base, **overrides}


def test_artifact_with_matching_hashes_and_name_passes(tmp_path: Path) -> None:
    directory, hashes = _artifact(tmp_path)
    assert rv.check_artifact(directory, PKG, "0.18.0", hashes) == WHEEL


def test_wrong_hash_fails(tmp_path: Path) -> None:
    directory, hashes = _artifact(tmp_path)
    hashes[WHEEL] = "0" * 64
    with pytest.raises(rv.ContractError, match="SHA256 mismatch"):
        rv.check_artifact(directory, PKG, "0.18.0", hashes)


def test_extra_or_missing_file_fails(tmp_path: Path) -> None:
    directory, hashes = _artifact(tmp_path)
    (directory / "extra.whl").write_bytes(b"x")
    with pytest.raises(rv.ContractError, match="differ from the expected"):
        rv.check_artifact(directory, PKG, "0.18.0", hashes)


def test_wrong_package_name_fails(tmp_path: Path) -> None:
    directory, hashes = _artifact(tmp_path)
    with pytest.raises(rv.ContractError, match="not a azure-functions-logging wheel"):
        rv.check_artifact(directory, "azure-functions-logging", "0.18.0", hashes)


def test_wrong_version_fails(tmp_path: Path) -> None:
    directory, hashes = _artifact(tmp_path)
    with pytest.raises(rv.ContractError, match="not version 0.19.0"):
        rv.check_artifact(directory, PKG, "0.19.0", hashes)


@pytest.mark.parametrize(
    ("override", "message"),
    [
        ({"package": "requests"}, "toolkit distributions"),
        ({"version": "0.18"}, "not X.Y.Z"),
        ({"version": "v0.18.0"}, "not X.Y.Z"),
        ({"mode": "snapshot"}, "mode"),
        ({"request_id": "short"}, "request_id"),
        ({"candidate_source_sha": "abc"}, "40-hex"),
        ({"candidate_hashes": "not json"}, "not valid JSON"),
        ({"candidate_hashes": json.dumps({WHEEL: "XYZ"})}, "lowercase SHA256"),
        ({"candidate_hashes": json.dumps({"../x.whl": "b" * 64})}, "invalid filename"),
        ({"candidate_artifact": ""}, "requires"),
    ],
)
def test_invalid_inputs_fail(override: dict[str, str], message: str) -> None:
    with pytest.raises(rv.ContractError, match=message):
        rv.validate_inputs(**_candidate(**override), standalone=False)


def test_candidate_hash_map_must_name_the_requested_version() -> None:
    hashes = json.dumps({"azure_functions_validation-0.17.0-py3-none-any.whl": "b" * 64})
    with pytest.raises(rv.ContractError, match="not version 0.18.0"):
        rv.validate_inputs(**_candidate(candidate_hashes=hashes), standalone=False)


def test_manual_candidate_needs_a_trusted_producer_run() -> None:
    with pytest.raises(rv.ContractError, match="producer_run_id"):
        rv.validate_inputs(**_candidate(), standalone=True)
    with pytest.raises(rv.ContractError, match="producer_repository must be"):
        rv.validate_inputs(
            **_candidate(producer_run_id="1", producer_repository="evil/fork"), standalone=True
        )
    ok = rv.validate_inputs(
        **_candidate(producer_run_id="1", producer_repository=f"yeongseon/{PKG}-python"),
        standalone=True,
    )
    assert ok["candidate_wheel"] == WHEEL


def test_called_candidate_rejects_producer_inputs() -> None:
    with pytest.raises(rv.ContractError, match="calling run"):
        rv.validate_inputs(**_candidate(producer_run_id="1"), standalone=False)


def test_published_mode_rejects_candidate_inputs() -> None:
    with pytest.raises(rv.ContractError, match="does not accept candidate"):
        rv.validate_inputs(**_candidate(mode="published"), standalone=True)
    ok = rv.validate_inputs(
        **_candidate(
            mode="published", candidate_artifact="", candidate_hashes="", candidate_source_sha=""
        ),
        standalone=True,
    )
    assert ok["mode"] == "published"


@pytest.mark.parametrize(
    ("results", "status"),
    [
        ({"prepare": "success", "smoke": "success", "host": "success"}, "verified"),
        ({"prepare": "success", "smoke": "failure", "host": "success"}, "failed"),
        ({"prepare": "failure", "smoke": "skipped", "host": "skipped"}, "failed"),
        ({"prepare": "success", "smoke": "cancelled", "host": "success"}, "cancelled"),
        ({"prepare": "success", "smoke": "skipped", "host": "success"}, "skipped"),
    ],
)
def test_status_is_verified_only_when_every_job_succeeded(
    results: dict[str, str], status: str
) -> None:
    assert rv.derive_status(results) == status


def _report_env(installed: str, results: dict[str, str]) -> dict[str, str]:
    needs = {
        "prepare": {"result": results["prepare"], "outputs": {"wheel": WHEEL}},
        "smoke": {"result": results["smoke"], "outputs": {"installed_version": installed}},
        "host": {"result": results["host"], "outputs": {"installed_version": installed}},
    }
    return {
        "RV_NEEDS": json.dumps(needs),
        "RV_PACKAGE": PKG,
        "RV_VERSION": "0.18.0",
        "RV_MODE": "published",
        "RV_REQUEST_ID": "request-0001",
    }


def test_report_fails_when_the_installed_version_differs() -> None:
    ok = {"prepare": "success", "smoke": "success", "host": "success"}
    assert rv.build_report(_report_env("0.18.0", ok))["status"] == "verified"
    assert rv.build_report(_report_env("0.17.0", ok))["status"] == "failed"


def test_check_installed_rejects_a_missing_distribution() -> None:
    with pytest.raises(rv.ContractError, match="not installed"):
        rv.check_installed("azure-functions-not-installed", "1.0.0", "0" * 64)


def test_assert_executed_rejects_skips_and_empty_runs(tmp_path: Path) -> None:
    out = tmp_path / "o.json"
    out.write_text(json.dumps({"tests": [{"nodeid": "a", "outcome": "skipped"}]}))
    with pytest.raises(rv.ContractError, match="non-passing"):
        rv.assert_executed(out, 1)
    out.write_text(json.dumps({"tests": []}))
    with pytest.raises(rv.ContractError, match="at least 1"):
        rv.assert_executed(out, 1)
    out.write_text(json.dumps({"tests": [{"nodeid": "a", "outcome": "passed"}]}))
    assert rv.assert_executed(out, 1) == 1


def test_workflow_contract() -> None:
    text = WORKFLOW.read_text(encoding="utf-8")
    workflow = yaml.load(text, Loader=yaml.BaseLoader)
    assert {"workflow_call", "workflow_dispatch"} <= set(workflow["on"])
    assert workflow["permissions"] == {"contents": "read"}
    assert workflow["concurrency"]["cancel-in-progress"] == "false"
    assert set(workflow["jobs"]) == {"prepare", "smoke", "host", "report"}
    assert workflow["jobs"]["report"]["needs"] == ["prepare", "smoke", "host"]
    for uses in re.findall(r"uses:\s*(\S+)", text):
        assert re.fullmatch(r"[\w./-]+@[0-9a-f]{40}", uses), uses
    assert "pull_request_target" not in workflow["on"]
    for job in workflow["jobs"].values():
        for step in job["steps"]:
            assert "${{" not in step.get("run", ""), step["name"]


def test_only_https_urls_are_fetched_and_unknown_scripts_fail() -> None:
    with pytest.raises(rv.ContractError, match="non-https"):
        rv._get("http://example.invalid/x")
    with pytest.raises(rv.ContractError, match="not installed"):
        rv.run_cli("azure-functions-no-such-script", [])
