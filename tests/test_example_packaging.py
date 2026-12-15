from pathlib import Path
import subprocess
import tomllib
import zipfile

from hatchling.build import build_editable
import pytest

from tests._isolation import EXAMPLES_DIR
from tools.recipe_discovery import recipe_files

pytestmark = pytest.mark.repo_infra

HATCHLING_RECIPES = tuple(
    pyproject
    for pyproject in recipe_files(EXAMPLES_DIR, "pyproject.toml")
    if tomllib.loads(pyproject.read_text(encoding="utf-8"))["build-system"]["build-backend"]
    == "hatchling.build"
)


@pytest.mark.parametrize("pyproject", HATCHLING_RECIPES, ids=lambda path: path.parent.name)
def test_documented_editable_install_builds_for_every_hatchling_recipe(
    pyproject: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """``pip install -e ".[dev]"`` fails when hatchling cannot pick the files to ship (#601)."""
    monkeypatch.chdir(pyproject.parent)

    build_editable(str(tmp_path))


def test_full_stack_crud_wheel_contains_flat_modules(tmp_path: Path) -> None:
    example = Path("examples/apis-and-ingress/full_stack_crud_api")

    subprocess.run(["uv", "build", "--out-dir", str(tmp_path)], cwd=example, check=True)
    wheel_path = next(tmp_path.glob("*.whl"))

    with zipfile.ZipFile(wheel_path) as wheel:
        names = wheel.namelist()

    assert "function_app.py" in names
    assert "models.py" in names


def test_full_stack_crud_editable_install_points_at_the_working_tree(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """An editable install must not ship copies of the flat modules.

    A copy in ``site-packages`` is imported by the Functions worker instead of the working
    tree, so edits to ``function_app.py`` are silently ignored until the package is reinstalled.
    """
    example = Path("examples/apis-and-ingress/full_stack_crud_api").resolve()
    monkeypatch.chdir(example)

    wheel_name = build_editable(str(tmp_path))

    with zipfile.ZipFile(tmp_path / wheel_name) as wheel:
        names = wheel.namelist()
        pth = next(name for name in names if name.endswith(".pth"))
        pth_target = wheel.read(pth).decode()

    assert "function_app.py" not in names
    assert "models.py" not in names
    assert str(example) in pth_target.splitlines()
