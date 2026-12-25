"""Contract tests for tools/release_verify.py and .github/workflows/release-verify.yml (#550)."""

from __future__ import annotations

import hashlib
import http.client
from importlib import metadata
import json
from pathlib import Path
import re
import time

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


def test_parse_hashes_requires_a_non_empty_object() -> None:
    with pytest.raises(rv.ContractError, match="non-empty"):
        rv.parse_hashes("[]")


def test_candidate_must_name_exactly_one_wheel() -> None:
    hashes = json.dumps({"a.tar.gz": "b" * 64})
    with pytest.raises(rv.ContractError, match="exactly one wheel"):
        rv.validate_inputs(**_candidate(candidate_hashes=hashes), standalone=False)
    with pytest.raises(rv.ContractError, match="not a wheel filename"):
        rv.check_wheel_name("nonsense.whl", PKG, "0.18.0")


def test_artifact_must_be_flat(tmp_path: Path) -> None:
    (tmp_path / "sub").mkdir()
    (tmp_path / "sub" / WHEEL).write_bytes(b"x")
    digest = hashlib.sha256(b"x").hexdigest()
    with pytest.raises(rv.ContractError, match="flat"):
        rv.check_artifact(tmp_path, PKG, "0.18.0", {WHEEL: digest})


def test_artifact_must_have_exactly_one_wheel(tmp_path: Path) -> None:
    (tmp_path / "a.tar.gz").write_bytes(b"x")
    digest = hashlib.sha256(b"x").hexdigest()
    with pytest.raises(rv.ContractError, match="exactly one wheel"):
        rv.check_artifact(tmp_path, PKG, "0.18.0", {"a.tar.gz": digest})


def _pypi_payload(wheel_bytes: bytes, version: str = "0.18.0") -> dict[str, object]:
    return {
        "info": {"version": version},
        "urls": [
            {
                "filename": WHEEL,
                "url": "https://files.example/w.whl",
                "digests": {"sha256": hashlib.sha256(wheel_bytes).hexdigest()},
            }
        ],
    }


def _fake_get(payload: dict[str, object], wheel_bytes: bytes) -> object:
    def get(url: str) -> bytes:
        return json.dumps(payload).encode() if url.endswith("/json") else wheel_bytes

    return get


def test_published_fetch_verifies_the_pypi_digest(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(rv, "_get", _fake_get(_pypi_payload(b"good"), b"good"))
    files = rv.fetch_published(PKG, "0.18.0", tmp_path, attempts=1, delay=0)
    assert files == {WHEEL: hashlib.sha256(b"good").hexdigest()}
    monkeypatch.setattr(rv, "_get", _fake_get(_pypi_payload(b"good"), b"tampered"))
    with pytest.raises(rv.ContractError, match="differs from PyPI digest"):
        rv.fetch_published(PKG, "0.18.0", tmp_path, attempts=1, delay=0)


def test_published_fetch_rejects_other_versions_and_missing_releases(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(rv, "_get", _fake_get(_pypi_payload(b"x", version="0.19.0"), b"x"))
    with pytest.raises(rv.ContractError, match="served 0.19.0"):
        rv.fetch_published(PKG, "0.18.0", tmp_path, attempts=1, delay=0)

    def missing(url: str) -> bytes:
        raise OSError("HTTP 404")

    monkeypatch.setattr(rv, "_get", missing)
    monkeypatch.setattr(time, "sleep", lambda _: None)
    with pytest.raises(rv.ContractError, match="not available from PyPI"):
        rv.fetch_published(PKG, "0.18.0", tmp_path, attempts=2, delay=0)


class _Dist:
    def __init__(self, version: str, direct_url: str | None) -> None:
        self.version = version
        self._direct_url = direct_url

    def read_text(self, name: str) -> str | None:
        return self._direct_url


def _direct(digest: str) -> str:
    return json.dumps({"archive_info": {"hashes": {"sha256": digest}}})


def test_check_installed_binds_version_and_wheel_hash(monkeypatch: pytest.MonkeyPatch) -> None:
    digest = "c" * 64
    monkeypatch.setattr(metadata, "distribution", lambda _: _Dist("0.18.0", _direct(digest)))
    with pytest.raises(rv.ContractError, match="expected 0.19.0"):
        rv.check_installed(PKG, "0.19.0", digest)
    with pytest.raises(rv.ContractError, match="installed wheel hash"):
        rv.check_installed(PKG, "0.18.0", "d" * 64)
    monkeypatch.setattr(metadata, "distribution", lambda _: _Dist("0.18.0", None))
    with pytest.raises(rv.ContractError, match="direct_url"):
        rv.check_installed(PKG, "0.18.0", digest)


def test_check_installed_rejects_a_source_checkout(monkeypatch: pytest.MonkeyPatch) -> None:
    digest = "c" * 64
    monkeypatch.setattr(metadata, "distribution", lambda _: _Dist("1.0.0", _direct(digest)))
    # `tests` is importable from a checkout, not from site-packages.
    with pytest.raises(rv.ContractError, match="not the installed wheel"):
        rv.check_installed("tests", "1.0.0", digest)


def test_run_cli_runs_an_entry_point_in_process(monkeypatch: pytest.MonkeyPatch) -> None:
    class Entry:
        def load(self) -> object:
            def main() -> None:
                print("hello")
                raise SystemExit(3)

            return main

    monkeypatch.setattr(metadata, "entry_points", lambda **_: [Entry()])
    assert rv.run_cli("tool", []) == (3, "hello\n")


@pytest.mark.parametrize(
    ("package", "outputs", "expected"),
    [
        ("azure-functions-scaffold", [(0, "")], "compiles"),
        ("azure-functions-doctor", [(0, "doctor 0.21.3"), (1, "diagnostic")], "diagnosed"),
        ("azure-functions-validation", [], "imported"),
    ],
)
def test_probe_exercises_a_package_specific_path(
    package: str,
    outputs: list[tuple[int, str]],
    expected: str,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    calls = iter(outputs)

    def fake(name: str, args: list[str]) -> tuple[int, str]:
        if name == "afs":
            target = Path(args[args.index("--destination") + 1]) / "probe-app"
            target.mkdir()
            (target / "function_app.py").write_text("x = 1\n")
        return next(calls)

    monkeypatch.setattr(rv, "run_cli", fake)
    monkeypatch.setitem(__import__("sys").modules, "azure_functions_validation", rv)
    assert expected in rv.probe(package, "0.21.3", tmp_path)


def test_probe_fails_when_the_cli_does_not_report_the_version(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(rv, "run_cli", lambda *_: (0, "doctor 9.9.9"))
    with pytest.raises(rv.ContractError, match="did not report"):
        rv.probe("azure-functions-doctor", "0.21.3", tmp_path)
    monkeypatch.setattr(rv, "run_cli", lambda *_: (2, "usage"))
    with pytest.raises(rv.ContractError, match="afs new failed"):
        rv.probe("azure-functions-scaffold", "0.8.0", tmp_path)


def test_report_for_a_candidate_carries_the_provenance() -> None:
    env = _report_env("0.18.0", {"prepare": "success", "smoke": "success", "host": "success"})
    env.update(
        RV_MODE="candidate",
        RV_CANDIDATE_ARTIFACT="dist",
        RV_CANDIDATE_SOURCE_SHA=SHA,
        RV_CANDIDATE_HASHES=json.dumps({WHEEL: "b" * 64}),
    )
    report = rv.build_report(env)
    assert report["candidate"]["source_sha"] == SHA
    assert report["candidate"]["file_hashes"] == {WHEEL: "b" * 64}


def test_main_reports_contract_failures_with_a_nonzero_exit(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    out = tmp_path / "github-output"
    monkeypatch.setenv("GITHUB_OUTPUT", str(out))
    args = ["validate-inputs", "--package", PKG, "--version", "0.18.0", "--mode", "published"]
    assert rv.main([*args, "--request-id", "request-0001"]) == 0
    assert "mode=published" in out.read_text()
    assert rv.main([*args, "--request-id", "x"]) == 1
    assert "contract violated" in capsys.readouterr().err

    (tmp_path / "art").mkdir()
    directory, hashes = _artifact(tmp_path / "art")
    ok = ["check-artifact", "--dir", str(directory), "--package", PKG, "--version", "0.18.0"]
    assert rv.main([*ok, "--hashes", json.dumps(hashes)]) == 0
    hashes[WHEEL] = "0" * 64
    assert rv.main([*ok, "--hashes", json.dumps(hashes)]) == 1

    env = _report_env("0.18.0", {"prepare": "success", "smoke": "failure", "host": "success"})
    for key, value in env.items():
        monkeypatch.setenv(key, value)
    report = tmp_path / "report.json"
    assert rv.main(["report", "--output", str(report)]) == 1
    assert json.loads(report.read_text())["status"] == "failed"

    outcomes = tmp_path / "o.json"
    outcomes.write_text(json.dumps({"tests": [{"nodeid": "a", "outcome": "passed"}]}))
    assert rv.main(["assert-executed", "--outcome-json", str(outcomes)]) == 0


def test_get_only_returns_a_200_https_body(monkeypatch: pytest.MonkeyPatch) -> None:
    class Response:
        def __init__(self, status: int) -> None:
            self.status = status

        def read(self) -> bytes:
            return b"body"

    class Connection:
        status = 200

        def __init__(self, host: str, port: int, timeout: int) -> None:
            assert (host, port) == ("pypi.org", 443)

        def request(self, method: str, path: str) -> None:
            assert (method, path) == ("GET", "/pypi/x/1.0.0/json?a=b")

        def getresponse(self) -> Response:
            return Response(Connection.status)

        def close(self) -> None:
            pass

    monkeypatch.setattr(http.client, "HTTPSConnection", Connection)
    assert rv._get("https://pypi.org/pypi/x/1.0.0/json?a=b") == b"body"
    Connection.status = 404
    with pytest.raises(OSError, match="HTTP 404"):
        rv._get("https://pypi.org/pypi/x/1.0.0/json?a=b")
