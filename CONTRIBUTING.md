# Contributing Guide

We welcome contributions to the `azure-functions-cookbook-python` project.

## Branch Strategy

Use GitHub Flow and branch from `main`.

Recommended branch prefixes:

- `feat/` for new features
- `fix/` for bug fixes
- `docs/` for documentation-only changes
- `chore/` for tooling and maintenance
- `ci/` for workflow updates

## PR review outcomes

Use the same decision labels for every PR, whether human-authored or AI-assisted:

- **`APPROVE`** a reviewed, non-blocking change; optional suggestions can accompany approval instead of delaying it.
- **`REQUEST_CHANGES`** for an actionable must-fix defect, with the affected code and required correction clearly identified.
- **`COMMENT`** when asking a question or when a review is not yet decisive. The author cannot approve their own PR; never imply an AI review is an independent human approval.
- Code approval and GitHub Actions **run approval** are separate. `action_required`, pending, failed or stale required CI checks do not permit merge, even if a code review is approved. Confirm final-head CI, resolved blocking findings, applicable independent/security/integration requirements and the maintainer's merge decision before merging.

See [AGENTS.md — PR review outcomes](AGENTS.md#pr-review-outcomes-common-decision-rules). Existing repository-specific branch, release, security and required-review safeguards continue to apply.

## Pull Request Review and Merge Policy

This section is the single source of truth for review and merge expectations.
`AGENTS.md`, the pull request template, and `docs/review-evidence-policy.md`
point here instead of restating it. Every contribution follows the same
process regardless of human or AI implementation (OpenCode, Codex, Claude
Code, ChatGPT, Copilot, etc.). No reviewer tool is a prerequisite.

**Routine PRs** (recipes, docs, tests, tooling): submit one focused,
issue-linked PR and check it against this list.

- Behavior: does the change do what the linked issue asks, and is the
  recipe or doc still accurate against the code and tests?
- Tests and docs: updated together with the behavior; coverage stays at 95% or above.
- Compatibility: supported Python range, dependency ranges, and documented
  invocations are not changed unintentionally.
- Safety: no secrets, no new anonymous endpoints, no unreviewed dependency or
  workflow changes.
- Description: explains scope, tests, affected docs, and checks not run.

Treat **required GitHub CI checks** at the final PR head as authoritative.
Local `make check-all` is recommended but not a separate mandatory gate; no
assumption is made about CI runner hosting. Branch protection, coverage,
security and docs gates are unchanged by this policy. Oracle and
agent-review outputs are advisory only. Resolve or disposition findings, then
the responsible maintainer decides on merge after verifying CI.

**High-risk PRs** (workflow permissions or secrets, release or publishing
configuration, the recipe-metadata guards, and policy files themselves) need
independent review tied to the reviewed commit. The scope list and what to
record are in [docs/review-evidence-policy.md](docs/review-evidence-policy.md).
Routine PRs do not need review transcripts or empty evidence fields.

## Documentation and Translations

- The English documentation (`README.md` and `docs/`) is **canonical**. A PR
  that changes documented behavior updates the English text and tests only.
- `README.ko.md`, `README.ja.md` and `README.zh-CN.md` are community-maintained
  **translation snapshots**. Each carries a machine-readable
  `translation-snapshot` comment and a visible banner naming the release of
  the English README it was last aligned with. A snapshot may lag behind
  `main`; readers are told to treat the English README as authoritative.
- Refresh the snapshots when a release changes user-facing documentation, or
  sooner for an important user-facing change. Update the banner version and
  date whenever you do; a refresh is its own PR and never blocks other work.
- Security and correctness warnings are the exception: when a change adds,
  removes or corrects one in the English README (for example an authentication
  default, an unsafe example, or a supported-version statement), update the
  same warning in each translation in the same PR, or replace the stale
  sentence in the translation with a link to the English text.
- CI enforces generated content (recipe tables, ecosystem counts) against the
  English README only. `tests/test_translation_policy.py` checks that every
  translation keeps its snapshot banner.

## Development Workflow

1. Create a branch from `main`.
   ```bash
   git checkout main
   git pull origin main
   git checkout -b feat/your-feature-name
   ```
2. Write code and tests.
3. Run the local quality gate when practical; required GitHub CI is authoritative.
   ```bash
   make check-all
   ```
4. Push and create a pull request.
   ```bash
   git push origin feat/your-feature-name
   ```

## Opening an Issue

Before creating or editing an issue (through the forms, API, or CLI), see
[AGENTS.md "Issue Conventions"](AGENTS.md#issue-conventions) — in particular the
"Repository scope" subsection: ground the issue in verified evidence from this
repository, search for duplicates, review every project name and link in the
title and body, and fetch the saved issue afterward to verify its title, body,
and labels.

### Contributor-reserved issues

Request assignment by commenting on the task and wait for the maintainer to
confirm ownership. Do not open duplicate PRs without coordination. Issues labeled
`good first issue` or `help wanted`, or assigned to or claimed by an external
contributor, are reserved for human contributors; other unassigned issues are not
automatically reserved.

Before automated implementation, check the task and related issues and PRs for
overlap with reserved work. Stop implementation in the overlapping scope and
report the concrete overlap without commenting on, implementing, opening duplicate
PRs for, closing, relabeling, or silently re-scoping reserved work. Only explicit
maintainer authorization naming that particular issue in the current task overrides
the reservation; a generic instruction to clear the backlog does not. For example,
an unrelated refactor that touches a contributor's assigned recipe must stop in
that scope and report the conflict rather than include the contributor's changes.

To reclaim inactive work, the maintainer contacts the contributor first and
explicitly confirms the ownership change; do not automatically unassign or close
stale issues. CI bots and routine issue triage retain their existing checks and
metadata duties, but do not authorize autonomous implementation or ownership
changes. Existing issue-first, PR-title, and tool-independent review rules remain
authoritative.

## Local development quickstart

Local development requires Python 3.11 through 3.14, as declared by
`requires-python` in `pyproject.toml`, plus GNU Make. No Azure subscription,
Azure Functions Core Tools, Azurite, Docker, or other cloud credentials are
required for the standard contributor checks.

Install [uv](https://docs.astral.sh/uv/getting-started/installation/) first. The
Makefile uses it to create the local virtual environment and install Hatch, and
Hatch then uses its uv installer to create the Python 3.11 default environment. uv
does not download an interpreter here: `make bootstrap` needs a Python on `PATH`
(set `PYTHON=python3.11` to choose one). An already bootstrapped checkout needs no
uv. From a fresh clone, bootstrap the repository-managed virtual environment and
Hatch environment with the existing Makefile target:

```bash
git clone https://github.com/yeongseon/azure-functions-cookbook-python.git
cd azure-functions-cookbook-python
make install
```

The Makefile needs a POSIX `make` and shell, so these commands work on Linux,
macOS and WSL 2 (recommended on Windows; clone inside the Linux filesystem). In
native PowerShell, `make` and `.venv\Scripts\hatch.exe` are not available. Install
uv, then create the environment and run the Hatch scripts the `make` targets wrap
(they are defined in `pyproject.toml`) yourself:

```powershell
uv venv --no-python-downloads --python 3.11 .venv
uv pip install --python .venv\Scripts\python.exe hatch
.venv\Scripts\hatch.exe env create
.venv\Scripts\hatch.exe run lint
```

The native PowerShell sequence has not been run end to end; WSL 2 is the
supported route on Windows. Any command that goes through the Makefile -- or a
lint/typecheck script that calls it -- needs WSL 2.

Then run the standard verification commands:

```bash
make test
make lint
make typecheck
make build
```

## Project Commands

```bash
make format      # Format code with ruff
make lint        # Lint with ruff
make typecheck   # Type check with mypy
make test        # Run the full suite (library + repository infrastructure)
make test-library  # Library lane: shipped-library and recipe behavior only
make test-infra    # Infrastructure lane: tools, scripts, workflows, Makefile, packaging
make cov         # Run tests with coverage
make check-all   # Run the full local gate
```

Tests that exercise repository tooling (`tools/`, `scripts/`, workflows, the
Makefile, packaging, generated artifacts) carry the `repo_infra` pytest marker
(module-level `pytestmark = pytest.mark.repo_infra`, or per test); everything
else is a library or recipe test. CI runs the library lane and the
infrastructure lane as separate steps of the `test` job with their own
coverage gates (`src` and `tools`, each 95%) and then the unchanged combined
95% gate, so neither lane can hide behind the other. Mark new tests of
repository machinery with `repo_infra`; unmarked tests count as library tests.

Before opening a PR, run `ruff format --check <changed-python-files>` (or
`ruff format <changed-python-files>` to fix them). `make format-check` checks
`src` and `tests` without changing files. CI checks those same trees and also
reports formatting failures on changed Python files in a dedicated step.

## GitHub Actions Pinning

All external `uses:` references in `.github/workflows/` MUST pin to a
full 40-character commit SHA with a trailing comment documenting the
released version or channel. Example:

```yaml
- uses: actions/checkout@de0fac2e4500dabe0009e67214ff5f5447ce83dd # v6
```

This applies to first-party (`actions/*`, `github/*`, `azure/*`) and
third-party Actions alike.

**Rationale.** Mutable tags (including immutable-looking version tags
like `@v6.0.1`) can be retroactively moved by an attacker who gains
write access to the upstream repository. The
[`tj-actions/changed-files` compromise (CVE-2025-30066, March 2025)](https://www.cisa.gov/news-events/alerts/2025/03/18/supply-chain-compromise-third-party-tj-actionschanged-files-cve-2025-30066)
demonstrated this exact failure mode: ~23,000 repositories had their CI
secrets exfiltrated, and only workflows that pinned to a commit SHA were
safe. GitHub's own guidance now identifies SHA pinning as
[the only way to use an Action as an immutable release](https://docs.github.com/en/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions#using-third-party-actions),
and OpenSSF Scorecard's
[`Pinned-Dependencies` check](https://github.com/ossf/scorecard/blob/main/docs/checks.md#pinned-dependencies)
flags anything weaker as Medium-risk.

Dependabot updates SHA-pinned references on the configured schedule and
keeps the trailing version comment in sync, so the human-readable
context never drifts from the pinned commit.

**Approved exceptions.** The following mutable refs are the only ones
permitted in this repository and are flagged with an inline comment at
the call site:

- `pypa/gh-action-pypi-publish@release/v1` — PyPA-maintained stable
  release channel; this pinning style is explicitly recommended upstream.
- Local composite actions (`uses: ./...`) — versioned with the repo.

When adding a new external Action, resolve the SHA with
`git ls-remote <repo-url> 'refs/tags/<tag>^{}'`. The trailing `^{}`
**dereferences** the ref to its target commit; without it, an
*annotated* tag returns the tag-object SHA instead of the commit SHA,
and the tag-object SHA is **not** a valid `uses:` target.

```bash
# Annotated tag — the two forms return *different* SHAs:
git ls-remote https://github.com/Azure/login 'refs/tags/v3.0.0' 'refs/tags/v3.0.0^{}'
# 93381592...   refs/tags/v3.0.0       <- tag object, do NOT pin to this
# 532459ea...   refs/tags/v3.0.0^{}    <- commit, pin to this one

# Lightweight tag — only the non-deref form returns a row, and it is
# already the commit SHA. Always include the `^{}` form anyway so the
# same command works for both tag types:
git ls-remote https://github.com/actions/setup-python 'refs/tags/v6' 'refs/tags/v6^{}'
```

Single-quote the `refs/...^{}` argument so the `{}` and `^` are not
interpreted by your shell (notably zsh with `EXTENDED_GLOB`).

## Example Coverage Policy

Examples are part of the supported API experience and should stay verified.

- Keep one representative example for each recipe category (HTTP, Blob, Cosmos DB, etc.).
- Keep one complex example for advanced integration patterns.
- Add or update smoke tests whenever an example changes.
- Prefer lightweight smoke coverage over infrastructure-heavy end-to-end tests.

## Adding Tests

Each new test covers a distinct public contract, regression, or failure mode.
Before adding one:

- Reuse an existing fixture or parameterization instead of a near-copy, and do
  not multiply per-recipe cases for a rule that one check over all recipes
  already enforces (for example `check_recipes`).
- Do not assert incidental implementation details, and do not add exhaustive
  redundant combinations.
- If a change grows the suite materially, say so in the PR with the measured
  cost (collected count and wall time before and after) and the risk it covers.

Reviewers check this in ordinary review. There is no count cap and no extra CI
job. Removing a test is fine when a retained test fails for the same mutation;
name that test in the PR.

## Comments and Docstrings in Recipes

Recipes under `examples/` are copied and run on their own, so comments should
explain what the code cannot. Write them in English and keep each recipe
self-contained (no cross-recipe imports and no boilerplate added just to hold
comments).

- Comment trigger and configuration caveats, security or privacy assumptions
  (for example an `ANONYMOUS` auth level), intentionally simplified code
  (in-memory state, simulated processing), and mock-versus-live limits.
- Say what the code does at its verification level; do not claim behavior that
  the recipe's `verification` value in `recipe.yaml` does not back.
- Skip line-by-line narration and setup steps that belong in the recipe README.
- Add a short docstring to a public entrypoint when it clarifies behavior; do
  not add one to every trivial handler.
- Fix comments that are incorrect or misleading, but do not mass-edit working
  recipes. This convention does not cover test comments.

## Example Layout: Flat vs App-Layout

Examples use one of two directory layouts. Pick the layout that matches the
amount of business logic the recipe demonstrates:

- **Flat layout** — a single `function_app.py` at the example root. Use this
  when the recipe has **at most one file of business logic** and exists mainly
  to show a trigger, binding, or configuration in isolation.
- **App-layout** — an `app/` package (`app/functions`, `app/services`,
  `app/core`, …) alongside `function_app.py`. Use this when the recipe
  **demonstrates service separation** or spans **more than two modules**, so
  the structure itself is part of what the recipe teaches.

When in doubt, prefer the flat layout: it keeps the copy-paste surface small.
Reach for app-layout only when the separation is the point of the recipe.

### Scaffolding a new flat recipe

Use the `new-recipe` target to generate a ready-to-run flat example that
already passes the auto-discovery and `recipe.yaml` metadata guards:

```bash
make new-recipe CAT=apis-and-ingress NAME=my_recipe DIFFICULTY=Beginner
```

`DIFFICULTY` must be one of `Beginner`, `Intermediate`, or `Advanced` — the
README recipe table requires every recipe to declare one.

This creates `examples/<CAT>/<NAME>/` with `function_app.py`, `README.md`,
`recipe.yaml`, `host.json`, `local.settings.json.example`, and `pyproject.toml`.
The generated `recipe.yaml` has no `docs_url` yet, since no matching
`docs/patterns/<CAT>/<slug>.md` page exists; add one only after writing that
page. Then implement the trigger logic and refine the description before
committing.


## Title Convention

This section is the single source of truth for issue, pull request, and commit titles in this repository. `AGENTS.md`, the pull request template, the issue forms, and the documentation site point here instead of restating the rules.

Issues, pull requests, and the final squash commit on the default branch all use:

```text
type: description
type(scope): description
```

- Write titles in English.
- `type` and `scope` are lowercase. Put exactly one space after the colon.
- `scope` is optional. Add it only when it narrows the area; do not add one just for uniformity.
- `description` states what changes and why, concisely. Start with a lowercase word, but keep the spelling of API names, acronyms, error codes, and proper nouns.
- No trailing period.
- No priority, size, status, or owner markers, and no bracket prefixes such as `[Bug]`, `[Feature]`, or `[WIP]`. Use labels and Draft pull requests instead.
- An issue title may describe the problem; the pull request title describes the change that resolves it. Keep them aligned when they cover the same work, without forcing identical wording when the scope differs.
- Do not put issue numbers in pull request titles. Link issues in the pull request body with `Closes #123` or `Refs #123`.

| type | use for |
|---|---|
| `feat` | a user-facing feature or capability |
| `fix` | a bug fix in product behavior |
| `docs` | documentation only |
| `test` | adding or changing tests |
| `perf` | a performance improvement |
| `refactor` | internal restructuring that keeps external behavior |
| `ci` | CI and automation workflows |
| `build` | build, packaging, and dependency changes |
| `chore` | maintenance that fits none of the above |
| `style` | formatting only, no behavior change |
| `revert` | reverting an earlier change |

A breaking change adds `!` before the colon: `type!: description` or `type(scope)!: description`. Whether a change is breaking, and how it is released, is decided by the Release Process in [AGENTS.md](AGENTS.md), not by the title alone. Release Please reads these titles from the squash commits on `main`: `fix` and `feat` drive the version bump, and the other types only shape the changelog.

Examples:

```text
fix(blob-and-file-triggers): decode blob URL paths before constructing storage clients
feat(recipe): add a Durable Functions fan-out/fan-in example
docs(readme): clarify the local setup steps
refactor!: rename the public configuration keys
```

Not accepted: `[Bug] crash on save` (bracket prefix, no type), `Fix: crash on save` (uppercase type), `feature: add export` (type not in the table), `fix: crash on save.` (trailing period), `fix: decode blob paths (#503)` (the pull request number belongs in the body).

Pull requests are squash-merged and the pull request title becomes the final commit title. GitHub appends the pull request number by itself, so `fix: decode nonempty NULL-only collection results` lands on `main` as `fix: decode nonempty NULL-only collection results (#503)`. Do not write that number into the title yourself — the check rejects a title ending in `(#123)`, because it would be doubled. Link the issue from the pull request body instead, for example `Closes #503`. The **PR title** check validates the format whenever a pull request is opened, edited, reopened, or updated. Individual commits on a branch are not checked.

Issue titles are not enforced. Anyone can open an issue without knowing this convention; maintainers adjust the title during triage.

### Breaking-change classification

Use `!` in a Conventional Commit/PR title, or a `BREAKING CHANGE:` footer in the **final squash commit**, only when a change makes an existing supported consumer usage incompatible or changes a supported observable contract incompatibly. Base the decision on verified behavior before and after the change, not on size, risk, security motivation, or which tool authored it. Public APIs, required configuration, authentication defaults, supported runtimes, published output formats, and generated application behavior may all be contracts. A security fix can be breaking if it changes a supported calling pattern; a refactor, dependency bump, CI scan, test change, or performance fix is not automatically breaking. When unsure, verify the affected contract before applying the marker. The existing PR-title check validates **syntax**, not compatibility. A squash commit marker influences Release Please; a Markdown `## BREAKING CHANGE` heading in a PR body alone does **not** guarantee that the final commit is marked breaking.

#### Cookbook examples

- **Breaking:** PR #431 changed existing paid-AI recipe HTTP routes from anonymous access to
  Function-key authentication for Azure invocations. Existing callers need a key or the
  explicit public-demo opt-in; the compatible local Core Tools behavior does not remove that
  deployed calling-contract change.
- **Not automatically breaking:** adding an exact-inventory security scan without changing
  a documented recipe invocation or output. Compatible internal refactoring is also not breaking.
- **Generated applications:** assess consumers of regeneration. A hypothetical generator change
  that requires a previously optional setting in regenerated apps is incompatible for those
  consumers, even when already deployed apps remain unchanged.
- **Uncertain contract:** inspect the documented invocation and its behavior before and after
  the change; do not classify it from the diff size or PR-title syntax alone.

## Releases

Merging to `main` does not publish anything. This repository is a collection of
runnable examples; it is not packaged or published to PyPI. The only workflow a
tag triggers is the read-only tag verification (`tag-verification.yml`: dependency
policy, build, packaging-metadata and clean-install checks), which uploads nothing.

Contributors never need to bump a version or create a tag. Release Please cuts a
versioned snapshot when its Release PR is merged, tagging the repository
for reference only -- no artifact is uploaded or published.

A release is a pinned GitHub recipe snapshot rather than a PyPI
package. The maintainer normally groups meaningful, verified changes
into **at most one planned snapshot every two weeks**, skipping quiet
periods. Urgent safety or broken-example corrections can be released
earlier with the reason documented in the Release PR. Contributors
do not need to schedule releases or bump versions.

See [recipe snapshot cadence](docs/release_process.md#recipe-snapshot-cadence)
for the verification and release decision procedure.

## Release verification contract

`.github/workflows/release-verify.yml` is the reusable downstream check a toolkit package runs
before it publishes (`workflow_call`) and that a maintainer can run by hand (`workflow_dispatch`).
Pin a caller to a reviewed cookbook commit SHA, never to a branch:

```yaml
jobs:
  verify-cookbook:
    permissions:
      contents: read
    uses: yeongseon/azure-functions-cookbook-python/.github/workflows/release-verify.yml@<cookbook-sha>
    with:
      package: azure-functions-validation
      version: 1.2.3
      mode: candidate
      candidate_artifact: release-dist
      candidate_hashes: ${{ needs.build.outputs.hashes }}   # {"<filename>": "<sha256>", ...}
      candidate_source_sha: ${{ github.sha }}
```

| Input | Applies to | Rule |
|---|---|---|
| `package` | both | one of the seven toolkit distributions (including `azure-functions-scaffold`) |
| `version` | both | `X.Y.Z` |
| `mode` | both | `published` (default) or `candidate` |
| `request_id` | both | optional, `[A-Za-z0-9._-]{8,80}`; defaults to `<run id>-<attempt>` |
| `candidate_artifact`, `candidate_hashes`, `candidate_source_sha` | candidate | all required: artifact name in the calling run, a JSON map of **every** file in the artifact to its SHA256, and the full 40-hex commit SHA |
| `producer_repository`, `producer_run_id` | manual candidate only | a manual candidate run must name the trusted producer run (`yeongseon/<package>-python` and its run ID); without them it fails as unsupported |

A manual **published** verification needs only `package` and `version` (plus an optional `request_id`) and
rejects every candidate input.

What it checks, in order, failing closed:

1. Inputs are valid. A candidate's wheel name must be the requested package and version.
2. Candidate: the producer run belongs to the package's own repository and its head SHA equals
   `candidate_source_sha`; the downloaded artifact contains exactly the files in `candidate_hashes`
   with matching SHA256 values and exactly one wheel. Published: PyPI serves exactly that version, and the
   downloaded wheel matches PyPI's digest (bounded retries for index propagation).
3. Both lanes re-verify the wheel hash, install the wheel's dependencies, then install **only that wheel** with
   `--force-reinstall --no-deps` inside the Hatch environment that runs the tests, and confirm the
   installed version and the wheel hash recorded by pip.
4. The offline smoke lane (`tests/e2e/test_smoke_examples.py` plus a package-specific probe: project
   generation for `azure-functions-scaffold`, a CLI diagnostic for `azure-functions-doctor`) and the Core
   Tools host lane (`tests/e2e/test_http_examples.py`, plus the package's live test where one exists,
   with Azurite) must each execute at least one test and skip none. The host lane calls `pytest`
   explicitly because the Hatch `e2e` script hard-codes `tests/e2e/` and would widen the selection.

The `report` job always runs. `status` is `verified` only when every job succeeded; otherwise it is
`failed`, `cancelled` or `skipped`, and the job itself fails, so a caller can never read an unverified package
as a success. Outputs: `status`, `requested_version`, `installed_version`, `artifact`, `evidence`,
`candidate_sha256`. The `release-verification-<package>-<version>-<mode>-<request id>-<attempt>` artifact holds
`release-verification.json` (package, request ID, both versions, status, job results, candidate artifact,
source SHA, file hashes, wheel and SHA256, run ID/attempt, caller repository and the cookbook revision that ran).

## Code of Conduct

Be respectful and inclusive. See our [Code of Conduct](CODE_OF_CONDUCT.md) for details.
