"""Static guard: ``@validate_http`` must never sit above a binding decorator.

When ``@validate_http`` is applied *above* (outer to) an Azure Functions binding
decorator (e.g. ``@app.route``, ``@app.durable_client_input``,
``@app.cosmos_db_output``), the validation decorator receives an SDK
``FunctionBuilder`` instead of the handler. As of azure-functions-validation
0.11.1 this raises a ``RuntimeError`` at import time, but importing every example
under every host configuration is expensive. This AST-only check statically
scans all example source files so a regressed recipe fails fast and clearly,
independent of whether the example is imported during the smoke/e2e suites.

See [how the worker binds handlers, §2](https://yeongseon.dev/azure-functions-python/platform/how-the-worker-binds-handlers/#binding)
-- why decorator order matters.
"""

from __future__ import annotations

import ast
from pathlib import Path
import sys

import azure.durable_functions as df
import pytest

from tests._isolation import EXAMPLES_DIR
from tools.recipe_discovery import recipe_files

pytestmark = pytest.mark.repo_infra


def _decorator_leaf_name(dec: ast.expr) -> str | None:
    """Return the final identifier of a decorator, or ``None``.

    Handles bare ``@name``, attribute ``@mod.name`` and call ``@mod.name(...)``.
    """
    node: ast.expr = dec.func if isinstance(dec, ast.Call) else dec
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        return node.attr
    return None


def _db_binding_receivers(tree: ast.AST) -> set[str]:
    """Names bound to a ``DbBindings(...)`` instance (e.g. ``db``).

    ``@db.output`` / ``@db.input`` are azure-functions-db wrappers, not Azure
    Functions SDK binding decorators, so they never produce a ``FunctionBuilder``.
    """
    receivers: set[str] = set()
    for node in ast.walk(tree):
        value: ast.expr | None = None
        targets: list[ast.expr] = []
        if isinstance(node, ast.Assign):
            value, targets = node.value, list(node.targets)
        elif isinstance(node, ast.AnnAssign) and node.value is not None:
            value, targets = node.value, [node.target]
        if isinstance(value, ast.Call) and _decorator_leaf_name(value) == "DbBindings":
            receivers.update(t.id for t in targets if isinstance(t, ast.Name))
    return receivers


def _is_binding_decorator(dec: ast.expr, db_receivers: frozenset[str] = frozenset()) -> bool:
    """Return ``True`` for an ``@<obj>.<name>(...)`` Azure Functions binding.

    Binding/trigger decorators are attribute accesses on the FunctionApp (or a
    Blueprint) instance -- ``@app.route``, ``@app.durable_client_input``, etc.
    ``@validate_http`` and ``@with_context`` are bare names, so they are not
    treated as bindings. Attribute decorators on a ``DbBindings`` instance
    (``@db.output``) are SDK-independent wrappers and are excluded.
    """
    node: ast.expr = dec.func if isinstance(dec, ast.Call) else dec
    return (
        isinstance(node, ast.Attribute)
        and isinstance(node.value, ast.Name)
        and node.value.id not in db_receivers
    )


def _find_dead_handlers(tree: ast.AST) -> list[str]:
    """Return handler names where ``@validate_http`` is above a binding decorator."""
    dead: list[str] = []
    db_receivers = frozenset(_db_binding_receivers(tree))
    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        validate_idx: int | None = None
        binding_indices: list[int] = []
        for i, dec in enumerate(node.decorator_list):
            if validate_idx is None and _decorator_leaf_name(dec) == "validate_http":
                validate_idx = i
            if _is_binding_decorator(dec, db_receivers):
                binding_indices.append(i)
        if validate_idx is None or not binding_indices:
            continue
        # index 0 is the topmost/outermost decorator; a binding below
        # @validate_http means @validate_http wrapped a FunctionBuilder.
        if any(validate_idx < binding_idx for binding_idx in binding_indices):
            dead.append(node.name)
    return dead


def _find_db_above_validate(tree: ast.AST) -> list[str]:
    """Return handler names where a ``DbBindings`` decorator is ABOVE ``@validate_http``.

    ``validate_http`` advertises passthrough params as positional-or-keyword but
    accepts only ``req`` positionally; azure-functions-db>=0.9.0 forwards the
    advertised signature positionally, so an outer ``@db.output``/``@db.input``
    raises ``TypeError`` (#503).
    """
    bad: list[str] = []
    db_receivers = _db_binding_receivers(tree)
    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        validate_idx: int | None = None
        db_indices: list[int] = []
        for i, dec in enumerate(node.decorator_list):
            if validate_idx is None and _decorator_leaf_name(dec) == "validate_http":
                validate_idx = i
            target = dec.func if isinstance(dec, ast.Call) else dec
            if (
                isinstance(target, ast.Attribute)
                and isinstance(target.value, ast.Name)
                and target.value.id in db_receivers
            ):
                db_indices.append(i)
        if validate_idx is not None and any(i < validate_idx for i in db_indices):
            bad.append(node.name)
    return bad


_APP_FACTORIES = frozenset({"FunctionApp", "DFApp", "Blueprint"})
# Public methods of the Azure Functions app (route, queue_output, durable_client_input, ...).
_BINDING_METHODS = frozenset(name for name in dir(df.DFApp) if not name.startswith("_"))
# Where the toolkit decorators come from; a same-named import from elsewhere is not exempt.
_TOOLKIT_MODULES = {
    "openapi": frozenset({"azure_functions_openapi", "azure_functions_openapi.decorator"}),
    "validate_http": frozenset({"azure_functions_validation"}),
}


def _app_receivers(tree: ast.AST) -> frozenset[str]:
    """Names bound to a ``FunctionApp``/``DFApp``/``Blueprint`` instance (``app``, ``bp``)."""
    receivers: set[str] = set()
    for node in ast.walk(tree):
        value: ast.expr | None = None
        targets: list[ast.expr] = []
        if isinstance(node, ast.Assign):
            value, targets = node.value, list(node.targets)
        elif isinstance(node, ast.AnnAssign) and node.value is not None:
            value, targets = node.value, [node.target]
        if isinstance(value, ast.Call) and _decorator_leaf_name(value) in _APP_FACTORIES:
            receivers.update(t.id for t in targets if isinstance(t, ast.Name))
    return frozenset(receivers)


def _module_file(module: str, level: int, source: Path) -> Path | None:
    """Resolve an imported module inside the recipe or the examples tree, else ``None``."""
    relative = Path(*module.split(".")) if module else Path()
    if level:
        roots = [source.parent.parents[level - 1] if level > 1 else source.parent]
    else:
        roots = [source.parent, *source.parents]
        roots = [root for root in roots if root == EXAMPLES_DIR or EXAMPLES_DIR in root.parents]
    for root in roots:
        for candidate in (root / relative.with_suffix(".py"), root / relative / "__init__.py"):
            if candidate.is_file():
                return candidate
    return None


def _imported_receivers(tree: ast.AST, source: Path | None) -> frozenset[str]:
    """Imported names that are apps: defined as one in the resolved module, else assumed.

    A name whose origin cannot be resolved is only treated as an app when it is used as
    ``@name.<Azure Functions app method>`` (see ``_is_app_binding``).
    """
    resolved: set[str] = set()
    if source is None:
        return frozenset()
    for node in ast.walk(tree):
        if not isinstance(node, ast.ImportFrom):
            continue
        target = _module_file(node.module or "", node.level, source)
        if target is None:
            continue
        try:
            origin = _app_receivers(ast.parse(target.read_text(encoding="utf-8")))
        except SyntaxError:
            continue
        resolved.update(alias.asname or alias.name for alias in node.names if alias.name in origin)
    return frozenset(resolved)


def _imported_names(tree: ast.AST) -> frozenset[str]:
    return frozenset(
        alias.asname or alias.name
        for node in ast.walk(tree)
        if isinstance(node, ast.ImportFrom)
        for alias in node.names
    )


def _toolkit_wrappers(tree: ast.AST) -> frozenset[str]:
    """Local names of ``openapi``/``validate_http`` imported from the toolkit packages."""
    names: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and not node.level:
            names.update(
                alias.asname or alias.name
                for alias in node.names
                if node.module in _TOOLKIT_MODULES.get(alias.name, ())
            )
    return frozenset(names)


def _is_app_binding(
    dec: ast.expr, receivers: frozenset[str], imported: frozenset[str] = frozenset()
) -> bool:
    node: ast.expr = dec.func if isinstance(dec, ast.Call) else dec
    if not (isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name)):
        return False
    name = node.value.id
    return name in receivers or (name in imported and node.attr in _BINDING_METHODS)


def _is_builder_safe_wrapper(dec: ast.expr, toolkit: frozenset[str]) -> bool:
    """Only ``openapi``/``validate_http`` imported from the toolkit packages are exempt.

    ``openapi`` registers metadata and returns the original ``FunctionBuilder`` unchanged
    (azure-functions-openapi 0.32.1 ``decorator()`` returns ``original_func``), so a binding
    below it still reaches the worker. A same-named local or third-party function is not that.
    """
    node: ast.expr = dec.func if isinstance(dec, ast.Call) else dec
    return isinstance(node, ast.Name) and node.id in toolkit


def _find_wrappers_above_binding(tree: ast.AST, source: Path | None = None) -> list[str]:
    """Return handler names where a wrapper decorator sits ABOVE a binding decorator.

    A binding decorator is ``@<receiver>.<name>`` where the receiver is a variable bound to
    a ``FunctionApp``, ``DFApp`` or ``Blueprint`` in the module, an imported name that the
    imported module (resolved from *source* inside the examples tree) defines as one, or any
    other imported name used with an Azure Functions app method (``route``, ``queue_output``,
    ...). Any other decorator (``@with_context``, ``@db.*``, an unknown ``@custom.wrap()``)
    returns a plain wrapper; a binding below it is applied to that wrapper's result, so the SDK
    ``FunctionBuilder`` is discarded and the worker reports
    ``Function <name> does not have a trigger`` (#616, #603, #619). Exempt: ``openapi``
    (returns the builder unchanged) and ``validate_http`` (above a binding it is reported by
    ``_find_dead_handlers``) when imported from the toolkit packages.
    """
    bad: list[str] = []
    receivers = _app_receivers(tree) | _imported_receivers(tree, source)
    imported = _imported_names(tree)
    toolkit = _toolkit_wrappers(tree)
    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        decorators = node.decorator_list
        kinds = [_is_app_binding(dec, receivers, imported) for dec in decorators]
        for i, dec in enumerate(decorators):
            if kinds[i] or _is_builder_safe_wrapper(dec, toolkit):
                continue
            if any(kinds[i + 1 :]):
                bad.append(node.name)
                break
    return bad


def test_no_example_places_a_wrapper_above_a_binding_decorator() -> None:
    offenders: list[str] = []
    for py_file in recipe_files(EXAMPLES_DIR, "*.py"):
        try:
            tree = ast.parse(py_file.read_text(encoding="utf-8"))
        except SyntaxError:
            continue
        for handler in _find_wrappers_above_binding(tree, py_file):
            rel = py_file.relative_to(EXAMPLES_DIR).as_posix()
            offenders.append(f"{rel}:{handler}")
    assert not offenders, (
        "A wrapper decorator (@with_context, @db.*) is placed ABOVE a binding decorator, so "
        "the function loses its trigger under the Functions worker (#616) in:\n  "
        + "\n  ".join(offenders)
        + "\nPut every binding decorator (@app.route, @app.durable_client_input, "
        "@app.queue_output, ...) above @with_context and the handler."
    )


_TOOLKIT = (
    "from azure_functions_openapi import openapi\n"
    "from azure_functions_validation import validate_http\n"
)
_QUEUE = "@app.queue_output(arg_name='q', queue_name='n', connection='c')\ndef h(req, q): ...\n"


def _flagged(source: str, path: Path | None = None) -> list[str]:
    return _find_wrappers_above_binding(ast.parse(source), path)


@pytest.mark.parametrize(
    "decorators",
    [
        "@with_context\n@openapi(summary='s')",
        "@custom.wrap()",
        "@custom.openapi(summary='s')",
        "@pkg.mod.wrap",
    ],
    ids=["with_context", "attribute-wrapper", "qualified-openapi", "dotted-wrapper"],
)
def test_wrapper_above_binding_is_flagged(decorators: str) -> None:
    source = (
        _TOOLKIT + "app = func.FunctionApp()\n@app.route(route='x')\n" + decorators + "\n" + _QUEUE
    )
    assert _flagged(source) == ["h"]


@pytest.mark.parametrize("factory", ["func.FunctionApp()", "df.DFApp()", "df.Blueprint()"])
def test_binding_first_and_toolkit_wrappers_are_accepted(factory: str) -> None:
    source = (
        _TOOLKIT
        + f"app = {factory}\n@app.route(route='x')\n@openapi(summary='s')\n"
        + _QUEUE.replace("def h", "@with_context\n@validate_http(body=B)\ndef h")
    )
    assert _flagged(source) == []


def test_toolkit_alias_import_is_exempt() -> None:
    source = (
        "from azure_functions_validation import validate_http as _validate_http\n"
        "app = func.FunctionApp()\n@app.route(route='x')\n@_validate_http(body=B)\n" + _QUEUE
    )
    assert _flagged(source) == []


@pytest.mark.parametrize(
    "preamble",
    [
        "from custom import openapi\n",
        "def openapi(**kwargs):\n    return lambda f: f\n",
        "from azure_functions_openapi_fake import openapi\n",
    ],
    ids=["third-party-import", "locally-defined", "lookalike-module"],
)
def test_openapi_not_from_the_toolkit_is_not_exempt(preamble: str) -> None:
    source = preamble + "app = func.FunctionApp()\n@app.route(route='x')\n@openapi()\n" + _QUEUE
    assert _flagged(source) == ["h"]


@pytest.mark.parametrize("method", ["route", "queue_output", "durable_client_input"])
def test_imported_app_with_a_binding_method_is_a_receiver(method: str) -> None:
    source = (
        "from other import app\n@app.route(route='x')\n@custom.wrap()\n"
        f"@app.{method}(arg_name='q')\ndef h(req, q): ...\n"
    )
    assert _flagged(source) == ["h"]


def test_imported_blueprint_with_a_binding_method_is_a_receiver() -> None:
    source = "from .blueprints import bp\n@bp.route(route='x')\n@custom.wrap()\n" + _QUEUE.replace(
        "app.", "bp."
    )
    assert _flagged(source) == ["h"]


def test_imported_name_without_a_binding_method_is_not_a_receiver() -> None:
    source = "from helpers import util\n@util.cache()\n@util.retry_policy()\ndef h(): ...\n"
    assert _flagged(source) == []


def test_imported_app_resolved_from_its_module(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    recipe = tmp_path / "recipe"
    recipe.mkdir()
    (recipe / "shared.py").write_text(
        "import azure.functions as func\nmy_app = func.FunctionApp()\n"
    )
    monkeypatch.setattr(sys.modules[__name__], "EXAMPLES_DIR", tmp_path)
    source = (
        "from shared import my_app\n@my_app.custom_hook()\n@custom.wrap()\n"
        "@my_app.queue_output(arg_name='q')\ndef h(req, q): ...\n"
    )
    assert _flagged(source, recipe / "function_app.py") == ["h"]


def test_no_example_places_validate_http_above_a_binding_decorator() -> None:
    offenders: list[str] = []
    for py_file in recipe_files(EXAMPLES_DIR, "*.py"):
        try:
            tree = ast.parse(py_file.read_text(encoding="utf-8"))
        except SyntaxError:
            continue
        for handler in _find_dead_handlers(tree):
            rel = py_file.relative_to(EXAMPLES_DIR).as_posix()
            offenders.append(f"{rel}:{handler}")
    assert not offenders, (
        "@validate_http is placed ABOVE a binding decorator (inactive validation, "
        "no endpoint metadata) in:\n  " + "\n  ".join(offenders) + "\n"
        "Move @validate_http BELOW the binding decorator (innermost) so it wraps "
        "the handler directly."
    )


def test_no_example_places_db_decorator_above_validate_http() -> None:
    offenders: list[str] = []
    for py_file in recipe_files(EXAMPLES_DIR, "*.py"):
        try:
            tree = ast.parse(py_file.read_text(encoding="utf-8"))
        except SyntaxError:
            continue
        for handler in _find_db_above_validate(tree):
            rel = py_file.relative_to(EXAMPLES_DIR).as_posix()
            offenders.append(f"{rel}:{handler}")
    assert not offenders, (
        "A DbBindings decorator (@db.output/@db.input) is placed ABOVE @validate_http "
        "(TypeError on azure-functions-db>=0.9.0, #503) in:\n  "
        + "\n  ".join(offenders)
        + "\nPlace it BELOW @validate_http, directly above the handler."
    )


_DB_SOURCE = """
db = DbBindings()
{decorators}
def h(req, out): ...
"""


def _tree(decorators: str) -> ast.AST:
    return ast.parse(_DB_SOURCE.format(decorators=decorators))


def test_db_output_below_validate_http_is_accepted_and_not_a_binding() -> None:
    tree = _tree("@app.route(route='x')\n@validate_http(body=B)\n@db.output('out', url='u')")
    assert _find_dead_handlers(tree) == []
    assert _find_db_above_validate(tree) == []


def test_db_output_above_validate_http_is_flagged() -> None:
    tree = _tree("@app.route(route='x')\n@db.output('out', url='u')\n@validate_http(body=B)")
    assert _find_db_above_validate(tree) == ["h"]
    assert _find_dead_handlers(tree) == []


def test_annotated_dbbindings_receiver_and_sdk_binding_still_detected() -> None:
    tree = ast.parse(
        "db: Any = DbBindings()\n@validate_http(body=B)\n@app.route(route='x')\ndef h(req): ...\n"
    )
    assert _find_dead_handlers(tree) == ["h"]
    assert _db_binding_receivers(tree) == {"db"}
