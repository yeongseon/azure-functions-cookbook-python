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
from collections.abc import Callable, Mapping
from dataclasses import dataclass
import inspect
from pathlib import Path
import sys

import azure.durable_functions as df
import azure.functions as func
import pytest

from tests._isolation import EXAMPLES_DIR
from tools.recipe_discovery import recipe_files

pytestmark = pytest.mark.repo_infra

_APP_FACTORIES = frozenset({"FunctionApp", "DFApp", "Blueprint"})
# Decorator methods of FunctionApp, DFApp and Blueprint (azure-functions 1.26.0,
# azure-functions-durable 1.7.0). Each registers a trigger or binding on, or otherwise
# returns, the SDK ``FunctionBuilder``, so a wrapper above one discards the builder.
# ``test_installed_sdk_adds_no_unlisted_app_methods`` fails when the installed SDK adds a
# public method that is in neither this set nor ``_NON_DECORATOR_METHODS``: classify it here.
_BINDING_METHODS = frozenset(
    {
        "activity_trigger",
        "assistant_create_output",
        "assistant_post_input",
        "assistant_query_input",
        "assistant_skill_trigger",
        "blob_input",
        "blob_output",
        "blob_trigger",
        "connector_trigger",
        "cosmos_db_input",
        "cosmos_db_input_v3",
        "cosmos_db_output",
        "cosmos_db_output_v3",
        "cosmos_db_trigger",
        "cosmos_db_trigger_v3",
        "dapr_binding_output",
        "dapr_binding_trigger",
        "dapr_invoke_output",
        "dapr_publish_output",
        "dapr_secret_input",
        "dapr_service_invocation_trigger",
        "dapr_state_input",
        "dapr_state_output",
        "dapr_topic_trigger",
        "durable_client_input",
        "embeddings_input",
        "embeddings_store_output",
        "entity_trigger",
        "event_grid_output",
        "event_grid_trigger",
        "event_hub_message_trigger",
        "event_hub_output",
        "function_name",
        "generic_input_binding",
        "generic_output_binding",
        "generic_trigger",
        "http_type",
        "kafka_output",
        "kafka_trigger",
        "mcp_prompt_trigger",
        "mcp_resource_trigger",
        "mcp_tool",
        "mcp_tool_trigger",
        "mysql_input",
        "mysql_output",
        "mysql_trigger",
        "orchestration_trigger",
        "queue_output",
        "queue_trigger",
        "retry",
        "route",
        "schedule",
        "semantic_search_input",
        "service_bus_queue_output",
        "service_bus_queue_trigger",
        "service_bus_topic_output",
        "service_bus_topic_trigger",
        "sql_input",
        "sql_output",
        "sql_trigger",
        "table_input",
        "table_output",
        "text_completion_input",
        "timer_trigger",
        "warm_up_trigger",
    }
)
# Public names of those classes that are not decorators.
_NON_DECORATOR_METHODS = frozenset(
    {
        "app_script_file",
        "auth_level",
        "get_functions",
        "register_blueprint",
        "register_functions",
        "validate_function_names",
    }
)
# Decorators that return their argument unchanged after attaching metadata: they neither produce
# nor hide the ``FunctionBuilder``, so they are neither a binding nor a wrapper.
_PASSTHROUGH_METHODS = frozenset({"mcp_tool_property"})
# Decorators that return a plain function, not a ``FunctionBuilder``: a wrapper, like
# ``@with_context``, so it must sit below every binding.
_PLAIN_WRAPPER_METHODS = frozenset({"durable_openai_agent_orchestrator"})
_NOT_BUILDER_METHODS = _PASSTHROUGH_METHODS | _PLAIN_WRAPPER_METHODS | _NON_DECORATOR_METHODS
# Methods that make an imported name count as an app.
_APP_METHODS = _BINDING_METHODS | _PASSTHROUGH_METHODS | _PLAIN_WRAPPER_METHODS
# Where the toolkit decorators come from; a same-named import from elsewhere is not exempt.
_TOOLKIT_MODULES = {
    "azure_functions_openapi": "openapi",
    "azure_functions_openapi.decorator": "openapi",
    "azure_functions_validation": "validate_http",
}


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


def _assigned_calls(tree: ast.AST) -> list[tuple[ast.Call, list[ast.expr]]]:
    """Every ``target = call(...)`` / ``target: T = call(...)`` with its targets."""
    found: list[tuple[ast.Call, list[ast.expr]]] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and isinstance(node.value, ast.Call):
            found.append((node.value, list(node.targets)))
        elif isinstance(node, ast.AnnAssign) and isinstance(node.value, ast.Call):
            found.append((node.value, [node.target]))
    return found


def _receivers(tree: ast.AST, factories: frozenset[str]) -> frozenset[str]:
    """Names bound to a call whose callee is one of *factories*."""
    return frozenset(
        target.id
        for call, targets in _assigned_calls(tree)
        if _decorator_leaf_name(call) in factories
        for target in targets
        if isinstance(target, ast.Name)
    )


def _db_binding_receivers(tree: ast.AST) -> frozenset[str]:
    """Names bound to a ``DbBindings(...)`` instance (e.g. ``db``).

    ``@db.output`` / ``@db.input`` are azure-functions-db wrappers, not Azure
    Functions SDK binding decorators, so they never produce a ``FunctionBuilder``.
    """
    return _receivers(tree, frozenset({"DbBindings"}))


def _module_file(module: str, level: int, source: Path) -> Path | None:
    """Resolve an imported module inside the recipe or the examples tree, else ``None``."""
    relative = Path(*module.split(".")) if module else Path()
    if level:
        # One dot is the importing file's package, each further dot goes one directory up.
        roots = [source.parents[level - 1]]
    else:
        roots = [source.parent, *source.parents]
        roots = [root for root in roots if root == EXAMPLES_DIR or EXAMPLES_DIR in root.parents]
    for root in roots:
        for candidate in (root / relative.with_suffix(".py"), root / relative / "__init__.py"):
            if candidate.is_file():
                return candidate
    return None


@dataclass(frozen=True)
class _Provenance:
    """Where a module's decorators come from; shared by every guard in this file.

    ``receivers`` are names that are apps (a ``FunctionApp``/``DFApp``/``Blueprint`` bound in
    the module, or imported from a module that defines one); ``imported`` are all names imported
    with ``from ... import``, which count as apps only when used with an Azure Functions app
    method. ``toolkit_names`` maps local names (aliases included) of ``openapi`` and
    ``validate_http`` imported from the toolkit packages, ``toolkit_modules`` maps local aliases
    of those packages (``import azure_functions_openapi as o``).
    """

    receivers: frozenset[str]
    imported: frozenset[str]
    toolkit_names: Mapping[str, str]
    toolkit_modules: Mapping[str, str]

    @classmethod
    def of(cls, tree: ast.AST, source: Path | None = None) -> _Provenance:
        resolved: set[str] = set()
        imported: set[str] = set()
        toolkit_names: dict[str, str] = {}
        toolkit_modules: dict[str, str] = {}
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom):
                imported.update(alias.asname or alias.name for alias in node.names)
                if not node.level:
                    toolkit_names.update(
                        {
                            alias.asname or alias.name: alias.name
                            for alias in node.names
                            if _TOOLKIT_MODULES.get(node.module or "") == alias.name
                        }
                    )
                target = source and _module_file(node.module or "", node.level, source)
                if target:
                    try:
                        origin = _receivers(
                            ast.parse(target.read_text(encoding="utf-8")), _APP_FACTORIES
                        )
                    except SyntaxError:
                        continue
                    resolved.update(
                        alias.asname or alias.name for alias in node.names if alias.name in origin
                    )
            elif isinstance(node, ast.Import):
                toolkit_modules.update(
                    {
                        alias.asname or alias.name: alias.name
                        for alias in node.names
                        if alias.name in _TOOLKIT_MODULES
                        and (alias.asname or "." not in alias.name)
                    }
                )
        return cls(
            receivers=_receivers(tree, _APP_FACTORIES) | resolved,
            imported=frozenset(imported),
            toolkit_names=toolkit_names,
            toolkit_modules=toolkit_modules,
        )

    def _app_attribute(self, dec: ast.expr) -> str | None:
        """The method name of ``@<app>.<name>`` when *app* is a receiver, else ``None``.

        An app is a known receiver, or any imported name used with an Azure Functions app method.
        """
        node: ast.expr = dec.func if isinstance(dec, ast.Call) else dec
        if not (isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name)):
            return None
        name = node.value.id
        if name in self.receivers or (name in self.imported and node.attr in _APP_METHODS):
            return node.attr
        return None

    def is_binding(self, dec: ast.expr) -> bool:
        """``@<app>.<name>`` that produces the SDK ``FunctionBuilder``."""
        attribute = self._app_attribute(dec)
        return attribute is not None and attribute not in _NOT_BUILDER_METHODS

    def is_passthrough(self, dec: ast.expr) -> bool:
        """``@<app>.<name>`` that returns its argument unchanged (``mcp_tool_property``)."""
        return self._app_attribute(dec) in _PASSTHROUGH_METHODS

    def toolkit(self, dec: ast.expr) -> str | None:
        """``"openapi"``/``"validate_http"`` when *dec* is that toolkit decorator, else ``None``.

        Recognised as ``@name`` (``from azure_functions_validation import validate_http``, with or
        without ``as``) and ``@module.name`` (``import azure_functions_openapi as o``). A
        same-named local, third-party or lookalike-module decorator is not the toolkit's.
        """
        node: ast.expr = dec.func if isinstance(dec, ast.Call) else dec
        if isinstance(node, ast.Name):
            return self.toolkit_names.get(node.id)
        if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name):
            module = self.toolkit_modules.get(node.value.id)
            if module is not None and _TOOLKIT_MODULES[module] == node.attr:
                return node.attr
        return None


def _functions(tree: ast.AST) -> list[ast.FunctionDef | ast.AsyncFunctionDef]:
    return [n for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]


def _find_dead_handlers(tree: ast.AST, source: Path | None = None) -> list[str]:
    """Return handler names where ``@validate_http`` is above a binding decorator."""
    provenance = _Provenance.of(tree, source)
    dead: list[str] = []
    for node in _functions(tree):
        decorators = node.decorator_list
        # index 0 is the topmost/outermost decorator; a binding below @validate_http means
        # @validate_http wrapped a FunctionBuilder.
        validate = [
            i for i, dec in enumerate(decorators) if provenance.toolkit(dec) == "validate_http"
        ]
        bindings = [i for i, dec in enumerate(decorators) if provenance.is_binding(dec)]
        if validate and any(validate[0] < i for i in bindings):
            dead.append(node.name)
    return dead


def _is_db_decorator(dec: ast.expr, db_receivers: frozenset[str]) -> bool:
    node: ast.expr = dec.func if isinstance(dec, ast.Call) else dec
    return (
        isinstance(node, ast.Attribute)
        and isinstance(node.value, ast.Name)
        and node.value.id in db_receivers
    )


def _find_db_above_validate(tree: ast.AST, source: Path | None = None) -> list[str]:
    """Return handler names where a ``DbBindings`` decorator is ABOVE ``@validate_http``.

    ``validate_http`` advertises passthrough params as positional-or-keyword but
    accepts only ``req`` positionally; azure-functions-db>=0.9.0 forwards the
    advertised signature positionally, so an outer ``@db.output``/``@db.input``
    raises ``TypeError`` (#503).
    """
    provenance = _Provenance.of(tree, source)
    db_receivers = _db_binding_receivers(tree)
    bad: list[str] = []
    for node in _functions(tree):
        decorators = node.decorator_list
        validate = [
            i for i, dec in enumerate(decorators) if provenance.toolkit(dec) == "validate_http"
        ]
        db = [i for i, dec in enumerate(decorators) if _is_db_decorator(dec, db_receivers)]
        if validate and any(i < validate[0] for i in db):
            bad.append(node.name)
    return bad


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
    (registers metadata and returns the builder unchanged: azure-functions-openapi 0.32.1
    ``decorator()`` returns ``original_func``) and ``validate_http`` (above a binding it is
    reported by ``_find_dead_handlers``), when they come from the toolkit packages.
    """
    provenance = _Provenance.of(tree, source)
    bad: list[str] = []
    for node in _functions(tree):
        decorators = node.decorator_list
        bindings = [provenance.is_binding(dec) for dec in decorators]
        for i, dec in enumerate(decorators):
            if bindings[i] or provenance.is_passthrough(dec) or provenance.toolkit(dec) is not None:
                continue
            if any(bindings[i + 1 :]):
                bad.append(node.name)
                break
    return bad


def _scan(finder: Callable[[ast.AST, Path], list[str]]) -> list[str]:
    offenders: list[str] = []
    for py_file in recipe_files(EXAMPLES_DIR, "*.py"):
        try:
            tree = ast.parse(py_file.read_text(encoding="utf-8"))
        except SyntaxError:
            continue
        for handler in finder(tree, py_file):
            offenders.append(f"{py_file.relative_to(EXAMPLES_DIR).as_posix()}:{handler}")
    return offenders


def test_no_example_places_a_wrapper_above_a_binding_decorator() -> None:
    offenders = _scan(_find_wrappers_above_binding)
    assert not offenders, (
        "A wrapper decorator (@with_context, @db.*) is placed ABOVE a binding decorator, so "
        "the function loses its trigger under the Functions worker (#616) in:\n  "
        + "\n  ".join(offenders)
        + "\nPut every binding decorator (@app.route, @app.durable_client_input, "
        "@app.queue_output, ...) above @with_context and the handler."
    )


def test_installed_sdk_adds_no_unlisted_app_methods() -> None:
    # The binding-method list above is version-controlled, not read from the SDK, so an SDK
    # release that adds a decorator must be classified by hand or the guard goes blind to it.
    # Older SDKs may lack some listed names; only unlisted installed names fail.
    installed = {
        name
        for cls in (func.FunctionApp, func.Blueprint, df.DFApp, df.Blueprint)
        for name in dir(cls)
        if not name.startswith("_")
    }
    unlisted = installed - _APP_METHODS - _NON_DECORATOR_METHODS
    assert not unlisted, (
        f"The installed Azure Functions SDK adds public app methods {sorted(unlisted)}. Add each "
        "to _BINDING_METHODS if it is a decorator that produces the FunctionBuilder, to "
        "_PASSTHROUGH_METHODS or _PLAIN_WRAPPER_METHODS if it is another kind of decorator, or to "
        "_NON_DECORATOR_METHODS if it is not one, in tests/test_validate_http_decorator_order.py."
    )


def _sdk_class(source: str, member: object, name: str) -> str:
    """Classify an SDK method from its source: binding, passthrough, wrapper or non-decorator."""
    if "_configure_function_builder" in source or "_invoke_df_decorator" in source:
        # azure.functions delegates the Durable decorators to the durable blueprint
        return "binding"
    if (
        isinstance(member, property)
        or "def decorator(func)" not in source
        and "wraps(func)" not in source
    ):
        return "non-decorator"
    # Not builder-producing: it either hands its argument back or returns a new plain function.
    return "passthrough" if "return func\n" in source else "wrapper"


def test_method_lists_match_the_installed_sdk_source() -> None:
    expected = {
        **dict.fromkeys(_BINDING_METHODS, "binding"),
        **dict.fromkeys(_PASSTHROUGH_METHODS, "passthrough"),
        **dict.fromkeys(_PLAIN_WRAPPER_METHODS, "wrapper"),
        **dict.fromkeys(_NON_DECORATOR_METHODS, "non-decorator"),
    }
    wrong: list[str] = []
    for cls in (func.FunctionApp, func.Blueprint, df.DFApp, df.Blueprint):
        for name in dir(cls):
            if name.startswith("_"):
                continue
            member = inspect.getattr_static(cls, name)
            source = "" if isinstance(member, property) else inspect.getsource(member)
            actual = _sdk_class(source, member, name)
            if expected.get(name, actual) != actual:
                wrong.append(
                    f"{cls.__name__}.{name}: listed as {expected[name]}, source says {actual}"
                )
    assert not wrong, wrong


def test_imported_app_http_type_is_a_binding_method() -> None:
    # FunctionApp.http_type returns a decorator through _configure_function_builder.
    source = (
        "from other import app\n@app.route(route='x')\n@custom.wrap()\n"
        "@app.http_type(http_type='mcp')\ndef h(req): ...\n"
    )
    assert _flagged(source) == ["h"]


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


@pytest.mark.parametrize(
    "imports, decorator",
    [
        ("from azure_functions_validation import validate_http as _v\n", "@_v(body=B)"),
        ("import azure_functions_openapi as o\n", "@o.openapi(summary='s')"),
        ("import azure_functions_openapi\n", "@azure_functions_openapi.openapi(summary='s')"),
        ("import azure_functions_validation as v\n", "@v.validate_http(body=B)"),
    ],
    ids=[
        "from-import-alias",
        "module-alias-openapi",
        "plain-module-openapi",
        "module-alias-validate",
    ],
)
def test_toolkit_alias_import_is_exempt(imports: str, decorator: str) -> None:
    source = (
        imports + "app = func.FunctionApp()\n@app.route(route='x')\n" + decorator + "\n" + _QUEUE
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


@pytest.mark.parametrize("method", ["get_functions", "register_functions", "auth_level"])
def test_imported_name_with_a_non_decorator_app_method_is_not_a_receiver(method: str) -> None:
    source = f"from helpers import util\n@util.cache()\n@util.{method}()\ndef h(): ...\n"
    assert _flagged(source) == []


def test_imported_name_without_a_binding_method_is_not_a_receiver() -> None:
    source = "from helpers import util\n@util.cache()\n@util.retry_policy()\ndef h(): ...\n"
    assert _flagged(source) == []


@pytest.mark.parametrize(
    "import_line, module_path, handler_path",
    [
        ("from shared import my_app", "shared.py", "function_app.py"),
        ("from .shared import my_app", "shared.py", "function_app.py"),
        ("from ..shared import my_app", "shared.py", "pkg/function_app.py"),
        ("from ...shared import my_app", "shared.py", "pkg/sub/function_app.py"),
    ],
    ids=["absolute", "one-dot", "two-dot", "three-dot"],
)
def test_imported_app_resolved_from_its_module(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    import_line: str,
    module_path: str,
    handler_path: str,
) -> None:
    recipe = tmp_path / "recipe"
    (recipe / handler_path).parent.mkdir(parents=True)
    (recipe / module_path).write_text(
        "import azure.functions as func\nmy_app = func.FunctionApp()\n"
    )
    monkeypatch.setattr(sys.modules[__name__], "EXAMPLES_DIR", tmp_path)
    source = (
        import_line + "\n@my_app.custom_hook()\n@custom.wrap()\n"
        "@my_app.queue_output(arg_name='q')\ndef h(req, q): ...\n"
    )
    assert _flagged(source, recipe / handler_path) == ["h"]


def test_no_example_places_validate_http_above_a_binding_decorator() -> None:
    offenders = _scan(_find_dead_handlers)
    assert not offenders, (
        "@validate_http is placed ABOVE a binding decorator (inactive validation, "
        "no endpoint metadata) in:\n  " + "\n  ".join(offenders) + "\n"
        "Move @validate_http BELOW the binding decorator (innermost) so it wraps "
        "the handler directly."
    )


def test_no_example_places_db_decorator_above_validate_http() -> None:
    offenders = _scan(_find_db_above_validate)
    assert not offenders, (
        "A DbBindings decorator (@db.output/@db.input) is placed ABOVE @validate_http "
        "(TypeError on azure-functions-db>=0.9.0, #503) in:\n  "
        + "\n  ".join(offenders)
        + "\nPlace it BELOW @validate_http, directly above the handler."
    )


_DB_SOURCE = (
    _TOOLKIT
    + """
app = func.FunctionApp()
db = DbBindings()
{decorators}
def h(req, out): ...
"""
)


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
        _TOOLKIT
        + "app = func.FunctionApp()\ndb: Any = DbBindings()\n"
        + "@validate_http(body=B)\n@app.route(route='x')\ndef h(req): ...\n"
    )
    assert _find_dead_handlers(tree) == ["h"]
    assert _db_binding_receivers(tree) == {"db"}


@pytest.mark.parametrize(
    "imports, decorator",
    [
        ("from azure_functions_validation import validate_http as _v\n", "@_v(body=B)"),
        ("import azure_functions_validation as v\n", "@v.validate_http(body=B)"),
        ("import azure_functions_validation\n", "@azure_functions_validation.validate_http()"),
    ],
    ids=["from-import-alias", "module-alias", "plain-module"],
)
def test_aliased_validate_http_above_a_binding_is_flagged_by_both_guards(
    imports: str, decorator: str
) -> None:
    source = imports + "app = func.FunctionApp()\n" + decorator + "\n@app.route(route='x')\n"
    tree = ast.parse(source + "def h(req): ...\n")
    # The wrapper guard exempts validate_http precisely because the dead-handler guard owns it.
    assert _find_dead_handlers(tree) == ["h"]
    assert _find_wrappers_above_binding(tree) == []


def test_validate_http_not_from_the_toolkit_is_not_the_dead_handler_guards_concern() -> None:
    tree = ast.parse(
        "from custom import validate_http\napp = func.FunctionApp()\n"
        "@validate_http(body=B)\n@app.route(route='x')\ndef h(req): ...\n"
    )
    assert _find_dead_handlers(tree) == []
    assert _find_wrappers_above_binding(tree) == ["h"]


def test_plain_wrapper_decorator_above_a_binding_is_flagged() -> None:
    # durable_openai_agent_orchestrator returns a plain generator_wrapper, not a FunctionBuilder.
    source = (
        "import azure.durable_functions as df\napp = df.DFApp()\n"
        "@app.durable_openai_agent_orchestrator\n@app.orchestration_trigger(context_name='c')\n"
        "def h(c): ...\n"
    )
    assert _flagged(source) == ["h"]
    imported = (
        "from other import app\n@app.durable_openai_agent_orchestrator\n"
        "@app.orchestration_trigger(context_name='c')\ndef h(c): ...\n"
    )
    assert _flagged(imported) == ["h"]


def test_plain_wrapper_decorator_below_the_binding_is_accepted() -> None:
    source = (
        "from other import app\n@app.orchestration_trigger(context_name='c')\n"
        "@app.durable_openai_agent_orchestrator\ndef h(c): ...\n"
    )
    assert _flagged(source) == []


@pytest.mark.parametrize("receiver", ["local", "imported"])
def test_passthrough_decorator_is_neither_a_binding_nor_a_wrapper(receiver: str) -> None:
    head = (
        "import azure.functions as func\napp = func.FunctionApp()\n"
        if receiver == "local"
        else "from other import app\n"
    )
    # Nothing builder-producing below it: not flagged.
    assert (
        _flagged(head + "@custom.wrap()\n@app.mcp_tool_property(arg_name='a')\ndef h(a): ...\n")
        == []
    )
    # A real binding below it: the wrapper above is flagged, mcp_tool_property is not.
    stack = "@app.mcp_tool_property(arg_name='a')\n@app.mcp_tool_trigger(arg_name='c')\n"
    both = head + stack + "def h(a, c): ...\n"
    assert _flagged(both) == []
    wrapped = head + "@custom.wrap()\n" + stack + "def h(a, c): ...\n"
    assert _flagged(wrapped) == ["h"]
