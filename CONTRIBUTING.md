# Contributing to TransferIQ

TransferIQ supports retrospective analysis of California hospital transfers. A change is successful when a researcher can trace a displayed result to the published observations, reproduce it and understand its limits.

**Project stage:** Engineering standards defined for the planned MVP. The Python environment, application, automated checks and deployment are separate implementation tasks. Commands in these guides describe the intended workflow after setup.

## Start with the decision the change affects

| If you are working on… | Consult |
|---|---|
| Source columns, units, missing values or release changes | [Data dictionary](docs/data-dictionary.md) |
| Populations, calculations, filters or clinical interpretation | [Analytics methodology](docs/analytics-methodology.md) |
| Python modules, naming, Streamlit or error handling | [Coding standards](docs/coding-standards.md) |
| Fixtures, test selection, coverage or release review | [Testing strategy](docs/testing-strategy.md) |

Read the root `AGENTS.md` and approved decisions in `architecture/` when available. Those documents are planned separately. Raise discrepancies with the owner before changing a calculation or an architectural boundary.

## Approval workflow

1. **Plan first.** Inspect the relevant files read-only. State the user question, expected behavior and affected measures. Identify any existing user edits.
2. **Specify the change.** List included and excluded work, paths, commands, dependencies, side effects, assumptions, risks, test cases and acceptance criteria. Include any changes to documentation and release expectations.
3. **Wait for explicit approval.** Discussion or positive feedback alone conveys no implementation authority. Approval covers one named task or phase. Stop and discuss any new work outside that scope.
4. **Implement a focused change.** Preserve unrelated work and source files. Keep analytics independent of UI rendering. Add a failing example for a defect, verify the fix and check adjacent measures for regressions.
5. **Verify and report.** List changed files, commands, outcomes, unmet criteria, limitations and skipped checks with reasons. Return to Planning Mode. Commits, pushes, deployment and subsequent phases require their own authorization.

## Development environment

The planned baseline is Python 3.12 with uv. After project initialization, use the selected interpreter in `.python-version`, dependencies in `pyproject.toml` and the uv-generated `uv.lock`. From the project root, an approved setup uses `uv lock --check` followed by `uv sync --locked`. Use `uv run --locked` for project commands. Synchronization can install packages and change the local environment.

Use uv exclusively for project dependencies. Before adding, removing or upgrading a package, justify the need, alternatives, security and licensing implications, affected dependency group and lockfile change. Obtain approval. Keep pytest, Ruff, Mypy and Coverage.py in development dependencies. Include the lockfile in an authorized commit. Never manually edit it or commit virtual environments, caches, generated reports, local secrets or temporary workbooks.

The planned package lives in `src/transferiq/`, the Streamlit entry point in `app.py`, tests in `tests/` and the original source files currently in `data/`. Resolve paths from project settings. Do not reorganize the supplied files during development.

## Review checklist

- [ ] Scope, commands and new dependencies were approved.
- [ ] Data changes identify source fields, analytical grain, filters, units and denominator.
- [ ] Suppression, reported zero and missing observations remain distinguishable in charts, tables and exports.
- [ ] The relevant [quality gates](docs/testing-strategy.md) passed. Evidence includes critical analytical assertions and package coverage where applicable.
- [ ] Updated documentation explains user-visible assumptions, limitations and any approved design change.
- [ ] No credentials, protected health information, unreviewed dataset redistribution or unrelated edits are included.

When a commit is authorized, review only intended changes and use a focused message such as “Preserve suppressed counts in demographic exports”. Never discard someone else's changes to obtain a clean working tree.

## Reporting a problem

Provide the release, page, selected filters, metric ID, expected and observed results, reproduction steps, environment versions and a sanitized error message. For numerical discrepancies identify the calculation population and source rows by aggregate key. Exclude credentials, patient details and unrestricted data dumps. Escalate suspected disclosure or inflated counts before publishing any affected result.
