#!/usr/bin/env python3
"""Contract checks for ``.github/workflows/release-verify.yml`` (stdlib only).

Every subcommand exits non-zero on a violated contract; the workflow never turns a failure into a
pass. Values reach this script as arguments (the workflow passes them through ``env``), never by
shell interpolation.

    validate-inputs   package / version / mode / request ID / candidate fields
    check-artifact    exact file set, per-file SHA256, wheel name and version
    fetch-published  download the requested version from PyPI and compare PyPI's digests
    check-installed   the installed distribution is the validated wheel
    probe             a package-specific path through the installed package
    assert-executed   a pytest outcome file proves tests ran and none were skipped
    report            write release-verification.json and derive the status
"""

from __future__ import annotations

import argparse
from collections.abc import Mapping, Sequence
import contextlib
import hashlib
import http.client
from importlib import metadata
import io
import json
import os
from pathlib import Path
import re
import sys
import tempfile
import time
from typing import Any
from urllib.parse import urlsplit

PACKAGES = (
    "azure-functions-db",
    "azure-functions-doctor",
    "azure-functions-langgraph",
    "azure-functions-logging",
    "azure-functions-openapi",
    "azure-functions-scaffold",
    "azure-functions-validation",
)
MODES = ("published", "candidate")
VERSION_RE = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$")
REQUEST_ID_RE = re.compile(r"^[A-Za-z0-9._-]{8,80}$")
SHA1_RE = re.compile(r"^[0-9a-f]{40}$")
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
FILENAME_RE = re.compile(r"^[A-Za-z0-9._+-]{1,200}$")
ARTIFACT_RE = re.compile(r"^[A-Za-z0-9._-]{1,100}$")
WHEEL_RE = re.compile(
    r"^(?P<dist>[A-Za-z0-9_.]+)-(?P<version>[^-]+)(-\d[^-]*)?-[^-]+-[^-]+-[^-]+\.whl$"
)
REPO_OWNER = "yeongseon"
PYPI_JSON = "https://pypi.org/pypi/{package}/{version}/json"


class ContractError(Exception):
    """A release-verification contract was violated."""


def normalize(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def expected_repository(package: str) -> str:
    """The only repository allowed to produce a candidate for *package*."""
    return "yeongseon/azure-functions-cookbook-python"  # REHEARSAL ONLY


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def parse_hashes(text: str) -> dict[str, str]:
    try:
        raw = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ContractError(f"candidate_hashes is not valid JSON: {exc}") from exc
    if not isinstance(raw, dict) or not raw:
        raise ContractError("candidate_hashes must be a non-empty JSON object")
    for name, digest in raw.items():
        if not isinstance(name, str) or not FILENAME_RE.fullmatch(name) or name.startswith("."):
            raise ContractError(f"candidate_hashes has an invalid filename: {name!r}")
        if not isinstance(digest, str) or not SHA256_RE.fullmatch(digest):
            raise ContractError(f"candidate_hashes[{name}] is not a lowercase SHA256")
    return dict(raw)


def validate_inputs(
    *,
    package: str,
    version: str,
    mode: str,
    request_id: str,
    candidate_artifact: str,
    candidate_hashes: str,
    candidate_source_sha: str,
    producer_run_id: str,
    producer_repository: str,
    standalone: bool,
) -> dict[str, str]:
    if package not in PACKAGES:
        raise ContractError(f"package {package!r} is not one of the toolkit distributions")
    if not VERSION_RE.fullmatch(version):
        raise ContractError(f"version {version!r} is not X.Y.Z")
    if mode not in MODES:
        raise ContractError(f"mode {mode!r} must be one of {MODES}")
    if not REQUEST_ID_RE.fullmatch(request_id):
        raise ContractError("request_id must match [A-Za-z0-9._-]{8,80}")
    candidate_fields = {
        "candidate_artifact": candidate_artifact,
        "candidate_hashes": candidate_hashes,
        "candidate_source_sha": candidate_source_sha,
    }
    out = {
        "package": package,
        "version": version,
        "mode": mode,
        "request_id": request_id,
        "expected_repository": expected_repository(package),
    }
    if mode == "published":
        extra = [
            k for k, v in {**candidate_fields, "producer_run_id": producer_run_id}.items() if v
        ]
        if extra or producer_repository:
            raise ContractError(f"published mode does not accept candidate inputs: {extra}")
        return out
    missing = [k for k, v in candidate_fields.items() if not v]
    if missing:
        raise ContractError(f"candidate mode requires {missing}")
    if not ARTIFACT_RE.fullmatch(candidate_artifact):
        raise ContractError("candidate_artifact has an invalid name")
    if not SHA1_RE.fullmatch(candidate_source_sha):
        raise ContractError("candidate_source_sha must be a full 40-hex commit SHA")
    hashes = parse_hashes(candidate_hashes)
    wheels = [name for name in hashes if name.endswith(".whl")]
    if len(wheels) != 1:
        raise ContractError("candidate_hashes must name exactly one wheel")
    check_wheel_name(wheels[0], package, version)
    if standalone:
        # A manual candidate needs an explicitly identified, trusted producer run.
        if not producer_run_id.isdigit():
            raise ContractError("a manual candidate run requires producer_run_id")
        if producer_repository != expected_repository(package):
            raise ContractError(
                f"producer_repository must be {expected_repository(package)} for {package}"
            )
    elif producer_run_id or producer_repository:
        raise ContractError("a called candidate run uses the calling run, not producer inputs")
    out["candidate_wheel"] = wheels[0]
    return out


def check_wheel_name(filename: str, package: str, version: str) -> None:
    match = WHEEL_RE.fullmatch(filename)
    if match is None:
        raise ContractError(f"{filename!r} is not a wheel filename")
    if normalize(match["dist"]) != normalize(package):
        raise ContractError(f"wheel {filename!r} is not a {package} wheel")
    if match["version"] != version:
        raise ContractError(f"wheel {filename!r} is not version {version}")


def check_artifact(directory: Path, package: str, version: str, hashes: Mapping[str, str]) -> str:
    """Verify the exact file set and every hash; return the wheel filename."""
    present = sorted(p.name for p in directory.rglob("*") if p.is_file())
    if any(p.parent != directory for p in directory.rglob("*") if p.is_file()):
        raise ContractError("the artifact must be flat (no subdirectories)")
    if present != sorted(hashes):
        raise ContractError(f"artifact files {present} differ from the expected {sorted(hashes)}")
    for name, expected in hashes.items():
        actual = sha256_file(directory / name)
        if actual != expected:
            raise ContractError(f"SHA256 mismatch for {name}: expected {expected}, got {actual}")
    wheels = [name for name in hashes if name.endswith(".whl")]
    if len(wheels) != 1:
        raise ContractError(f"expected exactly one wheel, found {wheels}")
    check_wheel_name(wheels[0], package, version)
    return wheels[0]


def _get(url: str) -> bytes:
    """GET an https URL (no redirects, no other schemes)."""
    parts = urlsplit(url)
    if parts.scheme != "https" or not parts.hostname:
        raise ContractError(f"refusing to fetch non-https URL {url!r}")
    connection = http.client.HTTPSConnection(parts.hostname, parts.port or 443, timeout=60)
    try:
        connection.request("GET", parts.path + (f"?{parts.query}" if parts.query else ""))
        response = connection.getresponse()
        if response.status != 200:
            raise OSError(f"HTTP {response.status} for {url}")
        return response.read()
    finally:
        connection.close()


def fetch_published(
    package: str, version: str, directory: Path, attempts: int = 8, delay: float = 15.0
) -> dict[str, str]:
    """Download exactly *version* from PyPI with bounded retries; return {filename: sha256}."""
    url = PYPI_JSON.format(package=package, version=version)
    last = "no attempt"
    for attempt in range(1, attempts + 1):
        try:
            data = json.loads(_get(url))
            if data["info"]["version"] != version:
                raise ContractError(f"PyPI served {data['info']['version']} for {version}")
            files = {f["filename"]: f for f in data["urls"]}
            wheels = [n for n in files if n.endswith(".whl")]
            if len(wheels) != 1:
                raise ContractError(f"expected exactly one wheel on PyPI, found {wheels}")
            check_wheel_name(wheels[0], package, version)
            wheel = files[wheels[0]]
            target = directory / wheels[0]
            target.write_bytes(_get(wheel["url"]))
            published = wheel["digests"]["sha256"]
            actual = sha256_file(target)
            if actual != published:
                raise ContractError(
                    f"downloaded wheel {actual} differs from PyPI digest {published}"
                )
            return {name: f["digests"]["sha256"] for name, f in files.items()}
        except (OSError, KeyError, json.JSONDecodeError) as exc:
            last = f"{type(exc).__name__}: {exc}"
            print(f"attempt {attempt}/{attempts} failed: {last}", file=sys.stderr)
            if attempt < attempts:
                time.sleep(delay)
    raise ContractError(f"{package}=={version} not available from PyPI: {last}")


def check_installed(package: str, version: str, wheel_sha256: str) -> str:
    """Check the distribution in *this* interpreter is the validated wheel."""
    try:
        dist = metadata.distribution(package)
    except metadata.PackageNotFoundError as exc:
        raise ContractError(f"{package} is not installed in this interpreter") from exc
    if dist.version != version:
        raise ContractError(f"installed {package} is {dist.version}, expected {version}")
    direct = dist.read_text("direct_url.json")
    if direct is None:
        raise ContractError("installed distribution has no direct_url.json: not a file install")
    info = json.loads(direct).get("archive_info", {})
    recorded = info.get("hashes", {}).get("sha256")
    if recorded is None and info.get("hash", "").startswith("sha256="):
        recorded = info["hash"].removeprefix("sha256=")
    if recorded != wheel_sha256:
        raise ContractError(f"installed wheel hash {recorded} != validated {wheel_sha256}")
    module = package.replace("-", "_")
    location = Path(__import__(module).__file__ or "").resolve()
    if "site-packages" not in location.parts:
        raise ContractError(f"{module} imported from {location}, not the installed wheel")
    return dist.version


def run_cli(name: str, args: Sequence[str]) -> tuple[int, str]:
    """Run an installed console script in-process through its entry point; return (code, output)."""
    found = metadata.entry_points(group="console_scripts", name=name)
    if not found:
        raise ContractError(f"console script {name!r} is not installed")
    entry = next(iter(found)).load()
    argv, sys.argv = sys.argv, [name, *args]
    buffer = io.StringIO()
    code = 0
    try:
        with contextlib.redirect_stdout(buffer), contextlib.redirect_stderr(buffer):
            try:
                entry()
            except SystemExit as exc:
                code = exc.code if isinstance(exc.code, int) else int(bool(exc.code))
    finally:
        sys.argv = argv
    return code, buffer.getvalue()


def probe(package: str, version: str, examples: Path) -> str:
    """Exercise a package-specific path through the installed distribution."""
    if package == "azure-functions-scaffold":
        with tempfile.TemporaryDirectory() as tmp:
            code, output = run_cli("afs", ["new", "probe-app", "--destination", tmp])
            if code != 0:
                raise ContractError(f"afs new failed ({code}): {output}")
            app = Path(tmp) / "probe-app" / "function_app.py"
            if not app.is_file():
                raise ContractError("scaffold did not generate function_app.py")
            compile(app.read_text(encoding="utf-8"), str(app), "exec")
        return "scaffold generated a project whose function_app.py compiles"
    if package == "azure-functions-doctor":
        code, output = run_cli("azure-functions-doctor", ["--version"])
        if code != 0 or version not in output:
            raise ContractError(f"doctor --version did not report {version}: {output}")
        target = examples / "apis-and-ingress/hello_http_minimal"
        code, output = run_cli("azure-functions-doctor", ["doctor", "--path", str(target)])
        if code not in (0, 1) or not output.strip():
            raise ContractError(f"doctor produced no diagnostic: rc={code}")
        return "doctor reported its version and diagnosed an example project"
    module = __import__(package.replace("-", "_"))
    return f"{module.__name__} imported from the installed wheel"


def assert_executed(outcome_json: Path, minimum: int) -> int:
    tests = json.loads(outcome_json.read_text(encoding="utf-8"))["tests"]
    counts: dict[str, int] = {}
    for test in tests:
        counts[test["outcome"]] = counts.get(test["outcome"], 0) + 1
    bad = {k: v for k, v in counts.items() if k != "passed"}
    if bad:
        raise ContractError(f"non-passing outcomes in {outcome_json}: {bad}")
    passed = counts.get("passed", 0)
    if passed < minimum:
        raise ContractError(f"only {passed} tests executed; at least {minimum} required")
    return passed


def derive_status(results: Mapping[str, str]) -> str:
    values = set(results.values())
    if values == {"success"}:
        return "verified"
    if "cancelled" in values:
        return "cancelled"
    if "failure" in values:
        return "failed"
    return "skipped"


def build_report(env: Mapping[str, str]) -> dict[str, Any]:
    needs = json.loads(env["RV_NEEDS"])
    results = {name: needs[name]["result"] for name in ("prepare", "smoke", "host")}
    status = derive_status(results)
    prepare = needs["prepare"].get("outputs", {})
    smoke = needs["smoke"].get("outputs", {})
    host = needs["host"].get("outputs", {})
    installed = {smoke.get("installed_version", ""), host.get("installed_version", "")}
    if status == "verified" and installed != {env["RV_VERSION"]}:
        status = "failed"
    candidate = env["RV_MODE"] == "candidate"
    return {
        "package": env["RV_PACKAGE"],
        "request_id": env["RV_REQUEST_ID"],
        "mode": env["RV_MODE"],
        "requested_version": env["RV_VERSION"],
        "installed_version": smoke.get("installed_version", ""),
        "host_installed_version": host.get("installed_version", ""),
        "status": status,
        "job_results": results,
        "artifact": prepare.get("wheel", ""),
        "candidate_sha256": prepare.get("wheel_sha256", "") if candidate else "",
        "candidate": {
            "artifact": env.get("RV_CANDIDATE_ARTIFACT", ""),
            "source_sha": env.get("RV_CANDIDATE_SOURCE_SHA", ""),
            "file_hashes": json.loads(env.get("RV_CANDIDATE_HASHES") or "{}"),
            "wheel": prepare.get("wheel", ""),
            "wheel_sha256": prepare.get("wheel_sha256", ""),
        }
        if candidate
        else None,
        "evidence": {
            "smoke_passed": smoke.get("passed", ""),
            "host_passed": host.get("passed", ""),
            "package_probe": smoke.get("probe", ""),
            "published_files": prepare.get("published_files", ""),
        },
        "cookbook": {
            "repository": env.get("RV_WORKFLOW_REPOSITORY", ""),
            "sha": env.get("RV_WORKFLOW_SHA", ""),
        },
        "run": {
            "id": env.get("GITHUB_RUN_ID", ""),
            "attempt": env.get("GITHUB_RUN_ATTEMPT", ""),
            "caller_repository": env.get("GITHUB_REPOSITORY", ""),
        },
    }


def _output(**values: str) -> None:
    path = os.environ.get("GITHUB_OUTPUT")
    for key, value in values.items():
        line = f"{key}={value}"
        print(line)
        if path:
            with open(path, "a", encoding="utf-8") as handle:
                handle.write(line + "\n")


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    v = sub.add_parser("validate-inputs")
    for name in (
        "package",
        "version",
        "mode",
        "request-id",
        "candidate-artifact",
        "candidate-hashes",
        "candidate-source-sha",
        "producer-run-id",
        "producer-repository",
    ):
        v.add_argument(f"--{name}", default="")
    v.add_argument("--standalone", action="store_true")
    c = sub.add_parser("check-artifact")
    c.add_argument("--dir", type=Path, required=True)
    c.add_argument("--package", required=True)
    c.add_argument("--version", required=True)
    c.add_argument("--hashes", required=True)
    f = sub.add_parser("fetch-published")
    f.add_argument("--dir", type=Path, required=True)
    f.add_argument("--package", required=True)
    f.add_argument("--version", required=True)
    i = sub.add_parser("check-installed")
    i.add_argument("--package", required=True)
    i.add_argument("--version", required=True)
    i.add_argument("--wheel-sha256", required=True)
    p = sub.add_parser("probe")
    p.add_argument("--package", required=True)
    p.add_argument("--version", required=True)
    p.add_argument("--examples", type=Path, default=Path("examples"))
    a = sub.add_parser("assert-executed")
    a.add_argument("--outcome-json", type=Path, required=True)
    a.add_argument("--minimum", type=int, default=1)
    r = sub.add_parser("report")
    r.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        if args.command == "validate-inputs":
            _output(
                **validate_inputs(
                    package=args.package,
                    version=args.version,
                    mode=args.mode,
                    request_id=args.request_id,
                    candidate_artifact=args.candidate_artifact,
                    candidate_hashes=args.candidate_hashes,
                    candidate_source_sha=args.candidate_source_sha,
                    producer_run_id=args.producer_run_id,
                    producer_repository=args.producer_repository,
                    standalone=args.standalone,
                )
            )
        elif args.command == "check-artifact":
            wheel = check_artifact(args.dir, args.package, args.version, parse_hashes(args.hashes))
            _output(wheel=wheel, wheel_sha256=sha256_file(args.dir / wheel))
        elif args.command == "fetch-published":
            files = fetch_published(args.package, args.version, args.dir)
            wheel = next(n for n in files if n.endswith(".whl"))
            _output(wheel=wheel, wheel_sha256=files[wheel], published_files=json.dumps(files))
        elif args.command == "check-installed":
            print(f"installed={check_installed(args.package, args.version, args.wheel_sha256)}")
        elif args.command == "probe":
            _output(probe=probe(args.package, args.version, args.examples))
        elif args.command == "assert-executed":
            _output(passed=str(assert_executed(args.outcome_json, args.minimum)))
        else:
            report = build_report(os.environ)
            args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
            _output(
                status=report["status"],
                requested_version=report["requested_version"],
                installed_version=report["installed_version"],
                artifact=report["artifact"],
                evidence=json.dumps(report["evidence"], separators=(",", ":")),
                candidate_sha256=report["candidate_sha256"],
            )
            return 0 if report["status"] == "verified" else 1
    except ContractError as exc:
        print(f"::error::release-verify contract violated: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
