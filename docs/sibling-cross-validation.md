# Sibling cross-validation

The **E2E Toolkit Matrix** workflow tests the cookbook against two dependency
axes: the latest compatible PyPI releases and every toolkit sibling's `main`
branch. Both axes run OpenAPI convergence/byte-consistency guards plus the
smoke and local Functions-host tiers.

Sibling release workflows should dispatch `sibling-release` after publishing:

```bash
gh api --method POST \
  repos/yeongseon/azure-functions-cookbook-python/dispatches \
  -f event_type=sibling-release \
  -f 'client_payload[package]=azure-functions-openapi' \
  -f 'client_payload[version]=0.30.0'
```

The caller needs a fine-grained PAT scoped only to this cookbook with
**Contents: read and write** permission, stored as a secret in the releasing
sibling. GitHub's default `GITHUB_TOKEN` is repository-scoped and cannot
dispatch another repository. The cookbook workflow itself uses only
`contents: read`, receives no caller secrets, and requires no Azure credentials.

The event payload is informational; every release dispatch runs both axes so a
fresh release is compared with current sibling source consistently.

## What each axis proves

The two axes are different evidence and are never merged into one result:

| Axis | Packages installed from | Evidence it gives |
| --- | --- | --- |
| `latest` | PyPI releases | What a reader gets today from `pip install`. |
| `main` | each sibling repository's `main` branch | What the next release would break or fix. |

`tools/verify_toolkit_source.py` fails a job whose packages come from the other place, and prints each
package's version (and, on `main`, the resolved git commit). The job summary of every run keeps that
list, so a result can be tied to exact versions and commits. A published release and `main` can
differ: a fix that is on `main` but not yet released shows up on only one axis. When that happens,
assert each side explicitly and remove the split once the fix is released, as
`tests/e2e/test_scaffold_generated_app.py` did for the webhook path that
`azure-functions-scaffold` 0.10.0 corrected.

The same test generates a project with `afs new`, imports it, and starts it on a local Functions
host to check its routes, methods and error responses with the toolkit set under test. Libraries are
not combined into one app: the generated project uses OpenAPI, Validation, Logging and Doctor only
because the scaffold template does; every other recipe stays a separate project.

## Run frequency

The workflow runs weekly, on manual dispatch and after each sibling release (`sibling-release`). A
run takes both axes in parallel: 3.6 to 6.2 minutes per job, about 10 to 12 job minutes per run
(runs 43895459205, 47957846399, 49435545901). A nightly schedule would run seven times as often,
roughly 80 job minutes a week instead of about 12, and would install the published toolkit wheels
seven times as often (see [CI package downloads](ci-package-downloads.md)). A release already
triggers a run, so a nightly run would add coverage only for unreleased changes on sibling `main`,
which the weekly run also reports. The schedule stays weekly.
