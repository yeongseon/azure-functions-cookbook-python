"""Regression tests for scripts/check_ecosystem_counts.py (#460)."""

from __future__ import annotations

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import check_ecosystem_counts as checker  # noqa: E402
import pytest

pytestmark = pytest.mark.repo_infra


def test_documented_counts_match_declared_dependencies() -> None:
    assert checker.find_drift(checker.count_declaring()) == []


def test_drift_is_reported_for_a_wrong_count() -> None:
    counts = checker.count_declaring()
    counts["azure-functions-openapi"] += 1
    problems = checker.find_drift(counts)
    assert any("azure-functions-openapi" in p for p in problems)
    assert len(problems) == 2  # English README and docs/toolkit-usage.md


def test_recipe_group_drift_is_reported() -> None:
    readme = (checker.REPO_ROOT / "README.md").read_text(encoding="utf-8")
    usage = checker.USAGE_DOC.read_text(encoding="utf-8")
    stale_readme = readme.replace("recipes declare at least one toolkit", "wrong count")
    stale_usage = usage.replace("recipes** are plain", "recipes** count changed")
    stale_usage = stale_usage.replace("| [Blob RAG Ingestion]", "Removed row: [Blob RAG Ingestion]")
    problems = checker._recipe_group_drift(stale_readme, stale_usage)
    assert len(problems) == 3
    assert "recipe table row totals differ" in problems[-1]
