# TransferIQ coding standards

[Contributor guide](../CONTRIBUTING.md) · [Data dictionary](data-dictionary.md) · [Analytics methodology](analytics-methodology.md) · [Testing strategy](testing-strategy.md)

These conventions govern future implementation. **Must** identifies a requirement, **should** a default that can be varied with a documented reason, and **may** an option.

## Module responsibilities

| Boundary | Responsibility | Review question |
|---|---|---|
| Data access | Locate trusted files, read Excel and metadata, fingerprint inputs | Can loading run without a dashboard? |
| Validation | Check schemas, grain, domains and release expectations | Does a bad input produce an actionable finding? |
| Transformation | Preserve raw values, normalize types and units, construct views | Is each conversion applied exactly once? |
| Analytics | Apply supported filters and calculate reproducible measures | Can pytest verify results without Streamlit? |
| Visualization | Build Plotly figures and format values from prepared results | Do axes, hover labels and units agree? |
| Streamlit | Navigation, session state, caching, input and rendering | Does the page reuse the same results for display and export? |

Dependencies flow from pages toward reusable services. Analytics must never import Streamlit or inspect session state. Keep shared models independent of pages. Resolve circular imports by relocating the shared responsibility. Prefer composition, small functions and standard dataclasses. Introduce inheritance, database layers and optimization only for demonstrated needs.

## Style and names

Follow [PEP 8](https://peps.python.org/pep-0008/) and [PEP 257](https://peps.python.org/pep-0257/). Use UTF-8, four spaces, double quotes, a final newline and Ruff formatting with an 88-character preferred width. Preserve indivisible URLs and clinical labels. Organize imports into standard library, third-party and local groups. Prefer absolute imports from `transferiq`, explicit relative imports for closely related modules where clearer, and no wildcard imports or path manipulation.

| Element | Convention | Examples |
|---|---|---|
| Packages, modules, variables, functions, parameters | snake_case | `clinical_demand`, `calculate_transfer_share`, `transfer_count` |
| Classes and exceptions | PascalCase | `ValidationResult`, `DataIntegrityError` |
| Immutable constants | UPPER_SNAKE_CASE | `DEFAULT_TOP_N` |
| Predicates | is_, has_, can_ where natural | `is_suppressed`, `has_missing_values`, `can_export` |
| Private module helpers | Leading underscore | `_validate_columns` |
| Test files and functions | test_ prefix | `test_demographics.py`, `test_preserves_reported_zero` |

Choose verbs that communicate the operation, such as load, validate, normalize, calculate, rank, build, format and render. Avoid names like `process_data` or `result2`. Use the [canonical field names](data-dictionary.md) consistently. Reserve `mdc_code` for verified official codes.

## Function contracts and typing

- Give each function one coherent responsibility, explicit inputs, predictable results and documented side effects. Keep common calculations in one place.
- Review functions exceeding roughly 40 logical lines, five parameters, three nested levels or complexity 10. These are prompts for review, not automatic failures.
- Annotate public interfaces, configuration, models, filters and return values with modern Python 3.12 types. Use built-in generics and union syntax. Limit `Any` to justified boundaries.
- Start strict Mypy checks on configuration, models and deterministic arithmetic. Expand to DataFrame transformations, visualization, pages and tests as their interfaces stabilize. Verify column contracts at runtime. Do not globally ignore missing imports.
- Use Google-style docstring sections where useful. Summarize behavior first. Document parameters, returns, exceptions and non-obvious assumptions. For a metric include population, denominator, units and missing-data behavior. Comments should explain important reasoning.
- Limit module state to immutable definitions, stable settings and named loggers. Keep filters and user results local to their session. Never mutate caller-owned or shared cached DataFrames unexpectedly. Avoid chained assignments and indiscriminate deep copies.

## Numerical and clinical correctness

Preserve original source column names at ingestion. Record every conversion in the dictionary. Keep counts as integers with explicit nullability, identifiers as strings, rates and shares as proportions and LOS in days. Preserve fractional days. Use `_percentage_points` for absolute differences and `_percent` only for an explicit percentage representation. Rank and aggregate before formatting. Follow [measurement and rounding rules](analytics-methodology.md).

A result should carry enough context for another caller to identify its release, metric, filters, units, denominator and limitations. Future AI tools must consume the same verified calculations. Do not introduce an AI framework or send data externally as part of ordinary development.

## Configuration, exceptions and logging

Use `pathlib` and project-relative configuration. Centralize filenames, source contracts, display defaults and release-specific thresholds. Keep expected regression results out of production calculations. Use environment variables or approved secret storage for sensitive settings.

Catch specific errors where recovery is possible. Preserve original exception context when translating errors. Distinguish unreadable sources, incompatible schemas, analytical integrity failures, invalid selections and configuration failures. An unexpected error may be caught at the application boundary only if it is logged and visibly reported. Never convert exceptions into zero or silently empty tables.

Configure standard Python logging centrally. Use DEBUG for diagnostics, INFO for successful operations, WARNING for documented limitations, ERROR for failed operations and CRITICAL for unrecoverable startup failures. Include module, release, source identifier and safe counts. Exclude credentials, identifiable data, complete records and sensitive inputs. Hide local paths and stack traces from users.

## Dashboard and file safety

- Validate selections against available dimensions. Use reusable metric cards, chart styles, loading indicators and distinct empty, unavailable and failure states. Provide readable contrast, labels beyond color, units, full clinical descriptions and accessible tabular alternatives.
- Cache trusted validated data at the application boundary. Key it by source content, release and relevant processing rules. Keep user-specific state out of shared caches. Measure latency before optimizing.
- Restrict reads to approved paths. Validate file type, size and structure before accepting any future upload. Avoid unsafe deserialization, arbitrary execution and untrusted HTML. Protect spreadsheet exports against formula interpretation while preserving genuine numeric values.

## Automated review

Use Ruff for formatting, imports and linting. Prioritize compatible E/W, F, I, N, UP, B and C4 rules. Select SIM, PIE, PT, RUF, D, C90 and security rules by scope. Review auto-fixes separately. Justify narrow suppressions and remove unused ones. Use [quality checks](testing-strategy.md) appropriate to the approved phase. A style check cannot establish that a clinical result is correct.
