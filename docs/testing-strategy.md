# TransferIQ testing strategy

[Contributor guide](../CONTRIBUTING.md) · [Coding standards](coding-standards.md) · [Data dictionary](data-dictionary.md) · [Metric definitions](analytics-methodology.md)

The following gates apply as each component is implemented. No operational test suite or tool configuration is implied by this document. Approval for a documentation task does not authorize environment changes.

## Test design

Use pytest, `test_*.py` modules and `test_` functions named for observable behavior. Arrange a minimal input, exercise one behavior and assert independent expected results. Parameterize boundary cases. Use exact equality for counts, labels, keys and statuses, explicit tolerances for analytical floats and exact strings for final display. Test display rounding on both sides of a midpoint and at the midpoint.

Keep reusable deterministic fixtures in `tests/fixtures/` and shared pytest setup in `tests/conftest.py`. Isolate mutable DataFrames per test. Use synthetic, clearly labeled examples for small cases and `tmp_path` for workbook and export tests. Avoid network calls, ordering dependencies and patient data. Never write into the supplied workbooks. Use the actual 2021 release for end-to-end and regression verification. Missing required source data blocks release verification even when synthetic tests pass.

Register markers as their suites appear. Use unit, validation, integrity, integration, regression and ui for the corresponding directories. Supplement with smoke, slow and requires_source_data for selection. Unexpected skips, missing suites or zero collected tests cannot satisfy an applicable gate.

## Minimum test matrix

| Suite under tests/ | Exercise | Essential assertions |
|---|---|---|
| unit | Demand, transfer rates and Pareto | Select only overall named MDCs. Verify a 0.025 rate displays as 2.50%. Check fixed vs selected share, descending order, ties, first 80% crossing and final full share of 1 |
| unit | Facilities and concentration | Group by ID, count repeated IDs once, preserve distinct IDs with similar names. Verify top-N independence. When implemented, HHI for 100%, equal halves, four equal shares and 70/30 is 10,000, 5,000, 2,500 and 5,800 respectively |
| unit | Outcomes and equity | Convert 19.7 to 0.197 once, preserve 5.5 days, compare subgroup rates in percentage points, distinguish Race and Language Other/Unknown, reject unsupported pooled or crossed measures |
| validation | Workbook and schema changes | Missing file, missing sheet, missing column, invalid type and empty sheet produce actionable errors. Column reordering works by name. Review extra columns and unknown categories |
| validation | Counts, rates and missingness | Reject negatives, fractions in counts, unknown suppression text, nonfinite values and out-of-range percentages. Check 0/1 proportions and 0/100 percentage bounds. Flag facility count 24 and accept 25 for this release |
| validation | Structural exceptions | Preserve Overall blanks, true zero, Less than 11, unexpected missing values and absent observations separately. Keep rates attached to suppressed counts without estimating counts |
| integrity | Keys and joins | Inject duplicate keys and mismatched names. Reject row multiplication. Verify pivot and left join against the release register below |
| integrity | Denominators and filters | Empty, zero and missing denominators produce unavailable results. All-null sums cannot become zero. Demographic rows cannot inflate clinical totals. A facility selection leaves statewide outcomes unchanged |
| integrity | Invariance | Shuffle input, reapply filters, change display precision and rerun pages. Confirm stable totals, deterministic tie order and unchanged caller DataFrames |
| integration | Excel through analytical views | Read original fields, validate keys, transform and reconcile. Replace a temporary workbook at the same path and confirm fingerprint-based cache invalidation |
| integration | Services through Plotly | Check trace types, category order, values, axis units, tooltips, cumulative line, threshold and unavailable heatmap cells. Avoid full serialized figure comparisons |
| integration | Filtered export | Re-read CSV as UTF-8 with identifier text preserved. Confirm rows, column order, units, filters, scope, suppression, empty selections and protection against formula-like text |
| regression | Published input | Verify the release register independently from production calculations |
| ui | Dashboard behavior | Exercise the AppTest and browser scenarios below |

Require explicit tests for disclosure protection, correct unit conversion, safe aggregation, valid denominators, join cardinality, filter independence and reconciliation even if coverage targets are exceeded.

## 2021 release register

Compare analytical values at source precision. Rounded entries below are presentation checks. Do not compare an unrounded ratio directly to a shortened display value.

| Observation | Expected |
|---|---|
| Encounter / location / outcome / total rows | 544 / 343 / 75 / 962 |
| Named MDCs / represented facility MDCs / absent facility MDCs | 25 / 14 / 11 |
| Distinct receiving IDs and names | 112 each |
| Duplicate analytical keys | 0 in each source |
| Encounter suppressed / explicit zero / structural blanks | 101 / 26 / 25 |
| Overall named / named subgroup / all-MDC subgroup observations | 25 / 499 / 20 |
| Suppressed counts by Payer / Age / Race / Language | 30 / 17 / 36 / 18 |
| Missing age combination | 65+ for Pregnancy, Childbirth & the Puerperium remains absent |
| Named transfers / published facility counts / difference | 37,439 / 22,798 / 14,641 |
| Published facility ratio | 60.9% displayed |
| Age, Race, Payer and Language summaries | 37,709 each, difference from named total 270 |
| Sex summary | 37,708, one below the other summaries |
| Multiple Significant Trauma | 381 overall, 380 across published sex groups |
| Circulatory / infectious / respiratory counts | 9,468 / 6,887 / 3,914 |
| Top three count and contribution | 20,269 and 54.1% displayed |
| First prefix reaching 80% | Eight categories, 31,199 transfers |
| Highest transfer rate | Transplants and Tracheostomies, 13.35% displayed |
| Highest mortality / AMA / median LOS | 19.7% / 11.6% / 29 days |
| Outcomes per MDC / explicit outcome zeros | 3 / 3 |
| Integrated clinical view | 25 unique rows, 37,439 clinical transfers, 22,798 published facility counts, 11 unavailable facility summaries |

On failure, check source fingerprints and metadata, then keys, transformations, filters, denominators, joins and rounding. Reproduce the difference independently. Preserve failing evidence. Never weaken a test, change expectations or skip a failure to get a pass. Obtain approval for a revised release baseline or methodology and preserve earlier expectations.

## Phase 3 analytical verification

Run `uv run --locked pytest tests/unit tests/integrity tests/integration tests/regression`
for focused analytical checks. The full measured suite remains the release gate.

The synthetic one-MDC fixture verifies unit conversions and incomplete groups.
The ranking fixture exercises ties and a missing receiving category. It is a
synthetic arithmetic example, not a reconciliation baseline. The 2021 tests
load the original release, verify all eight view sizes and compare independently
established clinical and facility totals. Include mutation checks on both
source inputs and service outputs, missing workbook isolation, and separate
coverage reports for analytics and transformation.

## Phase 4 dashboard checks

Run `uv run --locked pytest tests/ui -v` and
`uv run --locked pytest tests/integration -v`. The overview smoke tests use
the 2021 release. They check the default KPI values, navigation, reset,
empty selections, unavailable sources and the Burns facility gap. Integration
tests inspect numeric Plotly traces, cumulative shares, disclosure-safe CSV
round trips and content-based cache invalidation. Temporary test packages
isolate invalid workbook cases. Verify the installed browser separately
at desktop and narrow widths after restarting the local server. Check that
both overview panels fit, the sidebar is accessible, and the methodology
page stays independent of clinical filters.

## Streamlit and browser verification

Use [Streamlit AppTest](https://docs.streamlit.io/develop/api-reference/app-testing/st.testing.v1.apptest) with pytest for script execution, exceptions, state, widgets, metrics and messages. Run the entry point once before switching registered file-based pages. Switch using script-relative paths and rerun after changes. Verify compatibility against the locked Streamlit version.

1. Open the overview. Assert expected metric labels, values and no uncaught exceptions.
2. Navigate through every implemented page. Select Circulatory System and confirm 9,468 transfers. Change a facility and confirm that statewide outcomes remain unchanged.
3. Change the demographic dimension. Confirm allowed subgroup choices, clear stale selections, reset filters and verify repeatable defaults.
4. Exercise empty results, suppressed counts, missing facility rows, unreadable sources and independent page availability. Distinguish a visible failure from a valid empty selection.
5. Check the methodology page and download availability where supported.

AppTest cannot establish browser rendering fidelity. Separately inspect Plotly hover, zoom, chart labels, keyboard access, contrast, narrow and wide layouts and actual downloads in a browser. Verify CSV contents independently. Defer Playwright until browser-only regressions justify its maintenance cost.

## Quality commands

Run only after approval, from the project root with the relevant modules and development dependencies available. uv synchronization and execution can change the environment. Tests, Mypy, Ruff and coverage can create local artifacts. Keep caches, measurement files and HTML reports untracked.

| Gate | Command |
|---|---|
| Runtime and dependency inspection | `uv --version`, `uv tree --locked` |
| Verify and synchronize | `uv lock --check` then `uv sync --locked` |
| Verify interpreter | `uv run --locked python --version` |
| Formatting check | `uv run --locked ruff format --check .` |
| Lint | `uv run --locked ruff check .` |
| Type check | `uv run --locked mypy src app.py` and, once configured, `uv run --locked mypy tests` |
| Confirm collection | `uv run --locked pytest --collect-only` |
| Unit | `uv run --locked pytest tests/unit` |
| Validation and integrity | `uv run --locked pytest tests/validation tests/integrity` |
| Integration and regression | `uv run --locked pytest tests/integration tests/regression` |
| AppTest | `uv run --locked pytest tests/ui` |
| Startup smoke | `uv run --locked pytest tests/ui/test_app_startup.py -v` |
| Full suite | `uv run --locked pytest` |
| Full suite with branch measurement | `uv run --locked coverage run --branch --source=src/transferiq -m pytest` |
| Review missing lines | `uv run --locked coverage report --show-missing` |
| Analytics floor | `uv run --locked coverage report --include="*/transferiq/analytics/*" --fail-under=85` |
| Transformation floor | `uv run --locked coverage report --include="*/transferiq/transformation/*" --fail-under=85` |
| Validation floor | `uv run --locked coverage report --include="*/transferiq/validation/*" --fail-under=85` |
| Ingestion floor | `uv run --locked coverage report --include="*/transferiq/ingestion/*" --fail-under=80` |
| Models and configuration floor | `uv run --locked coverage report --include="*/transferiq/models/*,*/transferiq/config/*" --fail-under=80` |
| Optional local report | `uv run --locked coverage html` |
| Local browser check | `uv run --locked streamlit run app.py --server.headless=true --server.address=127.0.0.1` |

A successful measured full suite can replace a duplicate full run. Run reports against fresh results from the same revision. Verify that every selection matches the intended files, including unexecuted modules, on the target OS. Empty matches fail. Run each gate independently and retain every exit status. For the long-running server, verify a page actually renders, record failures and stop the test process afterward.

## Acceptance and evidence

- Require passing applicable checks and combined statement/branch coverage of **85% independently for analytics, transformation and validation**. Aim for 95% as they mature. Require 80% for ingestion and the models/configuration group. Monitor visualization at 70%, UI components at 60% and project-wide coverage as advisory indicators. Inspect per-file gaps. A high overall score cannot override a failed package or critical behavior.
- Limit early phases to existing components. Documentation changes need content, cross-reference and consistency checks. Data phases require source, validation and regression evidence. UI phases add integration, application and visual checks. Recheck all applicable gates before release.
- Record cold startup and warm filter latency on a named environment. Investigate slow operations before adding infrastructure. Review privacy, clinical caveats and export scope before release.
- Report commands, pass/fail counts, coverage by package, unresolved findings, skipped checks and reasons. Unmet required gates prevent completion. Return to Planning Mode.
- Future AI assessments must compare numerical answers with deterministic results, reject unsupported joins, preserve suppression, verify source and filter attribution and enforce approved tool access. These checks are outside the MVP.
