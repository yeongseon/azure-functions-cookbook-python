# AGENTS.md

## Purpose
`azure-functions-cookbook-python` provides practical recipes and runnable examples for Azure Functions Python v2 applications. It is the dogfood of the Azure Functions Python DX Toolkit — every recipe should be a real, runnable Function App that uses the toolkit libraries in production-realistic scenarios.

## Repository Identity

- Project: `azure-functions-cookbook-python`
- Project type: Python examples and recipes repository
- Runtime scope: Azure Functions Python v2 programming model
- Minimum supported Python: `3.11`
- Packaging: `pyproject.toml` with Hatch

## Read First
- `README.md`
- `CONTRIBUTING.md`
- `PRD.md`
- `DESIGN.md`
- `docs/`

## Working Rules

See [SECURITY.md](SECURITY.md) for runnable-recipe classifications, expiring
exceptions, redacted evidence and the reporting-versus-tag dependency policy.
Use `make security-manifest`, `make security-static`, `make security-semgrep`,
`make security-dependencies-report`, `make security-dependencies` (blocking), and
`make security-host` (opt-in real host). `make security` includes the expanded scan.

### Contributor-reserved issues

- Issues labeled `good first issue` or `help wanted`, or assigned to or claimed by
  an external contributor, are reserved for human contributors. Unassigned issues
  without these signals are not automatically reserved.
- Before automated implementation, check the task and related issues and PRs for
  reserved work. On concrete overlap, stop implementation in that scope and report
  the overlap; do not comment on, implement, open duplicate PRs for, close, relabel,
  or silently re-scope reserved work.
- Only explicit maintainer authorization naming that particular issue in the
  current task overrides the reservation. A generic instruction to clear the
  backlog does not. See [contributor guidance](CONTRIBUTING.md#contributor-reserved-issues).
- Contributors request assignment by commenting on the task; the maintainer
  confirms ownership. Reclaiming inactive work requires contacting the contributor
  and explicit maintainer confirmation, not automatic unassignment or stale closure.
- CI bots and routine issue triage may continue their existing checks and metadata
  duties; they do not authorize autonomous implementation or ownership changes.
  Existing issue-first and tool-independent review rules remain unchanged.

### Test Coverage
- Maintain test coverage at **95% or above** for committed changes and PRs.
- For optional local verification, run `hatch run pytest --cov --cov-report=term-missing -q`; required GitHub CI remains authoritative.
- Any PR that drops coverage below 95% must include additional tests to compensate.
- This is an examples/recipes repository — not a runtime library.
- All recipes must be runnable and tested against the supported Python versions.
- Runtime code must remain compatible with Python 3.11+.
- Keep recipe examples, documentation, and tests synchronized.
- When adding a new recipe, add a corresponding test and documentation entry.
- Each new test covers a distinct public contract, regression, or failure mode; reuse existing fixtures and parameterization, avoid redundant combinations, and explain material suite growth with measured cost (see CONTRIBUTING.md, "Adding Tests").

### Documentation & Translations
- English documentation (`README.md`, `docs/`) is canonical. Translated READMEs are labeled snapshots that may lag; they are refreshed at releases or important user-facing changes, and a PR is not blocked by translation drift.
- Exception: keep security/correctness warnings current in the translations in the same PR.
- Full policy: [CONTRIBUTING.md](CONTRIBUTING.md#documentation-and-translations).

### Recipe Quality Bar
- Treat recipe quality as the primary product surface.
- Prefer reusable patterns over one-off demos.
- Example code should stay simple enough to read, but realistic enough to be useful.
- New recipe work should include production considerations and local run instructions.
- Keep root planning documents in the repository root.
- Keep user-facing documentation in `docs/`.
- Keep pattern source material in `docs/patterns/`.
- Keep runnable sample code in `examples/`.
- `make check-all` must pass before merge.
- `make docs` must build successfully before merge.

### Action Pinning
- Pin every external GitHub Action `uses:` reference in `.github/workflows/` to a full commit SHA with a `# vX.Y.Z` comment.
- Only local composite actions (`uses: ./...`) may skip SHA pinning; document any exception with an inline comment at the call site.
- Dependabot updates SHA-pinned references on the configured schedule and opens PRs when new versions are available.

## PR review outcomes (common decision rules)

Apply the same outcome rules to human-authored and AI-assisted PRs. Review the actual diff, linked issue, compatibility, tests, documentation, safety and risks on the **current head commit**.

- **`APPROVE`** when the reviewed code has no substantive blocking finding. An optional improvement may be suggested in the approval; do not leave a clean external PR at `COMMENT` solely because of non-blocking polish. Re-evaluate if the head changes.
- **`REQUEST_CHANGES`** for a concrete must-fix correctness, regression, test, compatibility, security, safety or policy finding. Point to the affected code and an observable failure/acceptance condition; re-review after a fix.
- **`COMMENT`** for a question, preliminary/undecided review, or a non-decisional note. For a PR authored by the same GitHub account, GitHub self-approval is unavailable: record review findings honestly instead of manufacturing an independent approval.
- **Approval is not CI or workflow authorization.** A code review may be approved before CI finishes, but `action_required`, pending, failed, stale, skipped required checks or a workflow awaiting an external-contributor run authorization are **not** passing CI. The workflow-run authorization is separate from a PR `APPROVE`.
- **Merge only after all applicable gates.** Check required statuses on the final head, unresolved threads, repository-specific integration/security/independent-review requirements, protected paths and the maintainer's explicit merge decision. AI/bot output is advisory, never human approval or executed-test evidence. An approval never waives a release/publishing gate, permits admin bypass of failing checks, or authorizes automatic merging of security/workflow changes.

This section standardizes review **outcomes**, not branch protection, required reviewer counts, contributor reservations, release cadence or project-specific safety gates.

## Unified PR Review and Merge Policy

Agents must not request or re-request GitHub Copilot code review on pull requests,
including after new pushes. Do not wait for a Copilot review before merging.

The same standards apply to human-authored and AI-assisted changes. There is
no required AI-specific design, code review or approval route. The review
checklist, the CI-authoritative rule and the high-risk escalation live in
[CONTRIBUTING.md](CONTRIBUTING.md#pull-request-review-and-merge-policy);
do not restate them here. Required CI, branch protection (see "Merge Policy"
below), coverage, security and docs gates are unchanged.

## PR Workflow

**Always issue-first.** Before opening any PR:

1. Run `gh issue list` to check whether a tracking issue already exists for the change.
2. If no issue exists, create one following the Issue Conventions below before writing any code.
3. Open the PR only after the issue exists. The PR body **must** include `Closes #N` for every
   issue it resolves — never open a PR that cannot be traced back to an issue.

**Non-negotiable:** a PR without a linked issue will be rejected at review.

## Issue Conventions

Follow these conventions when opening issues so the backlog stays consistent with sibling DX Toolkit repositories.

### Repository scope

- Explain the problem, proposed work, acceptance criteria, and priority using
  verified evidence and user impact in this repository.
- Apply reusable ideas to this repository's actual code, configuration, and
  conventions. Another project's policy or implementation is not evidence that
  the same requirement applies here.
- Remove copied project names, issue links, process labels, and release
  assumptions that are unrelated to the requested work.
- Keep relevant technical evidence and source attribution, including actual
  dependencies, integrations, upstream defects, and official documentation.
  Explain the relationship and the work owned by this repository. Apply the
  same local-evidence requirement to explicitly requested comparisons.
- Before creating or editing an issue, search for duplicates and review every
  project name and repository link in the title and body. The issue must be
  understandable without following an unrelated project's issue or policy.
- After saving, fetch the issue again and verify the saved title, body, and
  labels before reporting completion. Apply these checks to issues created
  through the API or CLI as well as through the issue forms.

### Title

Titles for issues, pull requests, and commits follow the **Title Convention** in [`CONTRIBUTING.md`](CONTRIBUTING.md#title-convention), the single source of truth for the format and the allowed types.

### Body

Use the following sections, in order, omitting any that do not apply:

```
## Context
What problem this issue addresses and why now. Note the target release (e.g. vX.Y.Z) here if known.

## Acceptance Checklist
- [ ] Concrete, verifiable items.

## Out of scope
- Items intentionally excluded, with links to the issues that track them.

## References
- PRs, ADRs, sibling issues, external docs.
```

### Labels

- Apply at least one type label: `bug`, `enhancement`, `documentation`, or `chore` (`ci`, `test`, `question` where they fit).
- Every new issue gets `needs-triage` (issue forms and the `Triage new issues` workflow add it automatically; add it yourself when creating issues programmatically). **Do not remove it until validity, duplicate checks, repository scope, type, priority, and size have all been confirmed and saved.**
- Priority uses exactly one of the exact GitHub label names `priority: critical` / `priority: high` / `priority: medium` / `priority: low` (lowercase values; a space follows the colon). Never write P0/P1/P2.
  - `critical` — fix now: security issue, data loss, broken released package, or blocked release pipeline.
  - `high` — address before the next planned release; serious impact or no reasonable workaround.
  - `medium` — normal planned work; a workaround exists or scope is limited.
  - `low` — opportunistic polish or non-urgent improvement.
- Priority may be provisional while `needs-triage` is present. An external contributor without label permissions should describe urgency in the issue body.
- Give each actionable issue exactly one effort label using the **exact case-sensitive GitHub label names**: `size: XS` (up to half a working day), `size: S` (about one working day), `size: M` (about two to three working days), `size: L` (about four to five working days), or `size: XL` (more than five working days). Include implementation, tests, CI and docs in the estimate. These are estimates, not deadlines. Split independent or multi-concern work into focused repository-specific issues; retain `size: XL` only when a cohesive task cannot reasonably be split and its scope is justified. For umbrella trackers, size the tracking work itself, not the sum of child issues, and size each child independently.
- Completing triage is a deliberate maintainer/authorized-agent action: verify the issue is actionable, not a duplicate, has its appropriate type/area labels, **one `priority:*` and one `size:*` label**; then remove `needs-triage`. If any decision remains uncertain, leave `needs-triage` and record what is missing. Do not remove it merely because a priority label was assigned.
- Each triage pass must re-evaluate the **entire open-issue backlog in this repository** (not just the newest issue) for relative urgency, impact, release blockers, dependencies, duplication, and effort. Keep priorities consistent, adjust stale priority/size labels when evidence or scope changes, and state which issues should be addressed first. Reapply `needs-triage` if a material scope change invalidates a prior assessment.
- Use exactly one label from the four `priority: ...` values and one from the five `size: ...` values per actionable open issue. Priority is based on impact/urgency, not size; a small security defect may outrank a large enhancement. Do not introduce a separate ranking, project board, or shared cross-repository tracker.
- Add `area:*` labels when they exist in the repository.
- Use `blocker` only when the issue blocks a release.
- There is no work-in-progress label. Open unfinished pull requests as Draft PRs, and link the issue with `Fixes #N` so its in-progress state shows on the issue.

### Umbrella issues

When splitting a large piece of work into focused issues, keep the umbrella open as a tracker that links each child issue with a checkbox; close it once every child is closed or explicitly deferred.

### Project management model

This repository is **issue-based, not milestone-based**. Track and group work using issues plus the existing label taxonomy — do **not** introduce parallel structures.

- Plan and group multi-issue efforts with an **umbrella tracker issue** (see above) plus the existing `priority:*` labels. Do **not** create GitHub Milestones — none exist by design, and their absence is an intentional signal, not an oversight.
- Do **not** invent new label taxonomies (e.g. `epic:*`, `vNext`, release-tag labels) to group work. Reuse the approved `priority:*` and `size:*` labels, existing `area:*` labels, and umbrella issues. Propose other new labels in discussion and wait for explicit approval before creating them.
- Treat optional or tentative suggestions ("we could…", "it might be nice to…") as **discussion, not a directive**. Confirm intent before making any structural change to how work is tracked (milestones, labels, project boards, issue hierarchies).
- Before adding any organizational structure, check whether the repository already has an established convention. A category being empty or unused (zero milestones, no `epic:*` labels) is evidence to follow the existing pattern, not to introduce a new one.

## Validation
- `make test`
- `make lint`
- `make typecheck`
- `make build`

## Release Process

| Tool | Owns |
|---|---|
| **Release Please** | version decision, `__version__`, `CHANGELOG.md`, Release PR, tag, GitHub Release |
| **Hatch** | the `__version__` source (`src/azure_functions_python_cookbook/__init__.py`) |

- **Do NOT manually edit version strings, `CHANGELOG.md`, `.release-please-manifest.json`, or tags.** Release Please owns all of them.
- Releases are driven by **Conventional Commits** on `main`, but only **user-facing** types cut one: `fix:` → patch, `perf:`/`revert:` → patch, `feat:` → minor, `feat!:`/`fix!:`/`BREAKING CHANGE:` → breaking. While pre-1.0, `bump-minor-pre-major` keeps a breaking change on the `0.x` line.
- **`docs:`, `ci:`, `chore:`, `test:`, `build:`, `style:` and `refactor:` do not cut a release.** They are marked `"hidden": true` in `release-please-config.json`, which keeps them out of `CHANGELOG.md`; when a batch of commits contains nothing else, the release notes render empty and Release Please logs `No user facing commits found since <sha> - skipping` and opens no Release PR. Merging such a PR and seeing no version change is the intended outcome, not a broken pipeline. A breaking change still releases whatever its type is.
- There are **no release Makefile targets**; `make release-*`, `make changelog` and `make tag-release` were deleted.
- This repository is a content/examples project. A release produces a tag, a GitHub Release and a changelog entry for consumers to pin against. There is intentionally **no** PyPI publication.
- `release-please.yml` runs with `secrets.RELEASE_PLEASE_TOKEN` (a fine-grained PAT) so the required status checks run on the Release PR. **The PAT expires**; when it does, no Release PR appears. Regenerate it and update the secret before the expiry date.

### Flow
1. Merge Conventional-Commit PRs into `main`. Release Please keeps an open **Release PR** with the next version and the changelog.
2. Merging that Release PR tags the release commit and publishes the GitHub Release.

### Recipe snapshot cadence

- This repository publishes **tagged GitHub recipe snapshots, not PyPI
  distributions**. A snapshot should represent a coherent, reproducible,
  tested collection of recipes, not every merged example or tooling change.
- **Default:** aim for at most one planned snapshot every **two weeks**,
  when meaningful tested recipe changes are ready. Skip quiet periods and
  continue accepting normal documentation/example PRs without cutting tags.
- **Urgent exception:** a verified insecure example, materially misleading
  deployment instructions, or a widely broken released snapshot can justify
  an early correction. Record the impacted recipe and reason in the Release PR;
  do not impose a timer that blocks urgent repairs.
- Before a snapshot, verify the latest actual GitHub snapshot, updated recipe
  metadata and index, reproducible package/runtime constraints, offline tests
  and appropriate Functions-host/Azure evidence. Do not imply every recipe
  was tested in Azure when it was not.
- Release Please retains ownership of versions, tag, GitHub Release and
  `CHANGELOG.md`. No automatic release PR merge, calendar tag push, PyPI
  publication or alteration of previous snapshots. See
  [release process](docs/release_process.md#recipe-snapshot-cadence).

### Upstream Toolkit Release Gate
This cookbook is the dogfood verification gate for every toolkit library (`azure-functions-openapi`, `azure-functions-validation`, `azure-functions-logging`, `azure-functions-db`, `azure-functions-langgraph`, `azure-functions-scaffold`, `azure-functions-doctor`). When any of those libraries publishes a new release:
1. Upgrade to the freshly published version (`hatch run pip install -U "<package>>=X.Y,<1"`) and run `make test`.
2. Treat any new `RuntimeWarning`/`DeprecationWarning` surfaced by a toolkit library during the run as a release-blocking signal — decorator-order and API-drift problems are reported as warnings, so a clean run (zero warnings from toolkit packages) is required.
3. Bump the affected lower-bound pins (`<package>>=X.Y,<1`) across `pyproject.toml` and every example that pins the package, in the same verification PR, so examples are tested against the version they advertise.
4. The upstream release is **not** considered done until this cookbook passes on the published version.

## Golden Commands

Use Makefile entry points only. Do not bypass the Makefile in CI or contributor guidance.

| Purpose | Command |
| --- | --- |
| Environment setup | `make install` |
| Format code | `make format` |
| Check formatting (`src`, `tests`) | `make format-check` |
| Lint | `make lint` |
| Type check | `make typecheck` |
| Tests | `make test` |
| Coverage | `make cov` |
| Full validation | `make check-all` |
| Docs build | `make docs` |
| Package build | `make build` |

## Commit Rules

Titles for issues, pull requests, and commits follow the **Title Convention** in [`CONTRIBUTING.md`](CONTRIBUTING.md#title-convention), the single source of truth for the format and the allowed types.

## Pull Request Writing

- Make the title identify the concrete component and change in plain English; do not use unexplained internal risk codes (such as `R3`), review-round counters, phase IDs, or vague process jargon. Retain established technical terms and the Conventional Commit type, scope, and breaking-change marker.
- Make the description understandable without reading prior agent sessions or linked issues. Describe the actual risk and affected behavior in words, separate published changes from planned or local-only work, and preserve required review evidence and explicit maintainer authorization.
- When creating, updating, or reviewing a PR, check the title and description for these points and correct unclear wording before merge. Do not change release-generated or dependency-bot titles solely for style.

Write issues, pull requests, and commits following the title convention in `CONTRIBUTING.md`. Keep descriptions readable for maintainers, not as agent execution logs.

- Explain the change and its purpose using brief `Summary`, `Changes`, `Validation`, and `Related Issues` sections.
- Record actual checks and results; distinguish pending GitHub CI from completed local validation. Never claim an unrun test passed.
- Keep material compatibility and security implications, follow-up work, and stacked PR dependencies when relevant.
- Exclude routine AI review attempts, canceled tool work, raw provenance traces, empty risk fields, and repeated policy disclaimers. Report real findings and unresolved blockers.
- Apply the same approach to Codex, Claude, OpenCode, Copilot, and human-authored PRs, and inspect the saved title/body.
- For high-risk changes, follow the CONTRIBUTING review policy and `docs/review-evidence-policy.md`. This writing rule does not relax existing CI, review or release safeguards.

## Agent Rules

When using AI-assisted development:

- Prefer small, reviewable changes.
- Do not guess about behavior that can be verified.
- Keep repository structure aligned with sibling repositories.
- Update docs, examples, and tests together when behavior changes.

## Final Rule

If it is not automated, it will drift.
If it is not documented, it is not a stable rule.

## Merge Policy

- `main` requires a pull request, every required status check green, and all conversations resolved. It requires **zero approving reviews**: `yeongseon` is the only account with push access and GitHub forbids approving your own PR, so a required approval could only ever be met by an administrator bypass. The required checks are what guard `main`.
- **Never use `gh pr merge --admin` to skip a failing or pending required check.**
- Review is still expected, just not enforced. An AI review (`COMMENTED`) is not an approval.
- **Dependabot:** `pip` patch/minor updates auto-merge on green CI. `github-actions` updates never auto-merge — confirm each pinned SHA matches its claimed tag (`git ls-remote --tags <repo>`, compare against the dereferenced `^{}` commit) before merging. `dependabot-automerge.yml` enforces the split. A `pip` update auto-merges only when it changes `pyproject.toml` alone and leaves the published requirements unchanged (runtime dependencies, extras other than `dev`/`docs`, `requires-python`, build requirements); anything else is merged by a maintainer.
- If a second maintainer ever gets push access, raise the approval count back to 1.
