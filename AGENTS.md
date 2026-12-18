# TransferIQ – AI coding assistant governance and development standards

**AGENTS.md · Version 1.0 · Project root**

**Planning Mode is the default. Explicit approval is required before implementation.**

## Purpose and authority

Read this document at the start of every TransferIQ task and development session. It governs requirements, architecture, implementation, data engineering, clinical analytics, testing, documentation, refactoring, dependency management, deployment and future AI integration.

Follow higher-priority system and platform instructions. The project owner's explicit instructions take precedence over project defaults. Resolve material conflicts or ambiguity with the owner before implementation. A roadmap, recommendation or design discussion grants no implementation authority.

Use the following references for detailed engineering requirements.

- [Contributing](CONTRIBUTING.md) covers the development workflow and review checklist.
- [Coding standards](docs/coding-standards.md) defines Python, typing and UI conventions.
- [Testing strategy](docs/testing-strategy.md) defines test scenarios, commands and release gates.
- [Data dictionary](docs/data-dictionary.md) maps published fields to analytical fields.
- [Analytics methodology](docs/analytics-methodology.md) defines KPI-001 through KPI-019, populations, units and limitations.

## 1. Project overview

### 1.1 Purpose, objectives and users

TransferIQ – Hospital Transfer Intelligence Platform supports retrospective research and operational planning for acute care hospital transfers. Clinical researchers, hospital executives, transfer center administrators, healthcare operations teams, analysts and quality professionals need reproducible evidence about clinical demand, published receiving activity, aggregate outcomes and demographic differences.

Identify populations for further investigation, explain data quality and coverage, and provide traceable analytical reporting. Protect clinical meaning and statistical integrity throughout.

### 1.2 Scope

The planned MVP includes Executive Overview, Clinical Transfer Demand, Receiving Facility Intelligence, Clinical Outcomes, Patient Demographics and Health Equity, and Data Quality and Methodology. The Clinical Category Explorer and advanced facility comparisons are planned enhancements. Each requires its own approved implementation scope.

Real-time transfer coordination, EHR integration, acceptance workflows, bed management, patient-level analytics, clinical risk prediction, automated decisions, forecasting, external AI integration and production deployment are outside the MVP.

### 1.3 Source datasets

The initial release is California Department of Health Care Access and Information (HCAI) Patient Discharge Data for January–December 2021. Preserve these files under `data/` and their published contents.

- `hospital-transfers-by-major-diagnostic-category-mdc-encounters.xlsx`
- `hospital-transfers-by-major-diagnostic-category-mdc-locations.xlsx`
- `hospital-transfers-by-major-diagnostic-category-mdc-outcomes.xlsx`
- `data-dictionary-transfers.csv`, `data-dictionary-locations.csv`, `data-dictionary-outcomes.csv` and `datapackage.json`

Leave the duplicate outcome dictionary untouched. The three workbooks contain 962 aggregate observations. Section 9 records the release baselines. Calculate production results from validated sources. Never substitute test expectations for calculations.

### 1.4 Technical direction and future goals

The planned baseline is Python 3.12, uv, Streamlit, Pandas, OpenPyXL, Plotly, NumPy where directly needed, dataclasses, TOML, standard logging, pytest, Ruff, Mypy, Coverage.py and Git. Verify installed versions from actual project configuration. This list does not authorize initialization or installation.

Allow for comparable annual releases, verified hospital metadata, geographic analysis, advanced reporting, lightweight analytical storage, organizational hosting and governed AI tools. Introduce these only when separately justified and approved.

## 2. Mandatory approval workflow

### 2.1 Planning Mode

Start every new task, phase and session in Planning Mode unless the owner explicitly authorizes a specific implementation activity for the current scope. Do not carry unfinished implementation authority into another session by assumption.

You may inspect existing datasets, files and Git state through read-only methods, analyze requirements and data quality, research options, discuss trade-offs and propose dependencies, directory structures, documentation, tasks, tests and acceptance criteria. Present conceptual diagrams or pseudocode only when requested. Avoid incidental writes during inspection.

Without explicit approval, never:

- Write implementation code, create or edit files or directories, or generate configuration on disk.
- Initialize projects, create environments, install, remove or upgrade packages, migrate databases or execute environment-changing commands.
- Generate processed data, modify datasets, apply formatters or start services.
- Delete, rename, move or overwrite files, change Git state, deploy or publish artifacts.

If an operation might change the workspace or environment, explain the side effects and seek approval first.

### 2.2 Authorization

Enter Implementation Mode only for an explicitly authorized task. “Approved, implement Phase 1” authorizes Phase 1 alone. “Go ahead and implement” applies only when the immediate proposed scope is unambiguous.

“Looks good”, “continue”, “continue discussing”, “show me the approach”, “prepare a proposal” and requests to review or explain a design do not authorize implementation. Clarify consequential ambiguities. Approval for one phase never authorizes the next.

### 2.3 Before implementation

Present all of the following before asking for explicit approval.

1. Explain the objective, intended outcome and included and excluded work.
2. Identify the files and directories to create, modify, rename or remove.
3. List commands and tool operations, including installation, environment changes, formatting, validation and tests.
4. Identify dependencies, prerequisite phases, assumptions, decisions and material risks to clinical integrity, security, compatibility and maintainability.
5. Define expected results, measurable acceptance criteria and how each will be verified.
6. Request explicit authorization and wait for it.

Include required supporting changes in the plan. Avoid repeated requests for work already authorized within the same scope.

### 2.4 During implementation

Confirm the scope, inspect relevant existing work and preserve unrelated changes. Implement only approved changes. Run the relevant approved checks, investigate failures within scope and assess acceptance criteria.

Do not add features, introduce dependencies, reorganize directories, refactor unrelated code, revise clinical calculations, change architecture or alter deployment scope independently.

If a problem requires an out-of-scope change, **stop implementation**. Preserve completed work, explain the issue and impact, present options and list the additional paths and commands. Obtain explicit approval before proceeding.

### 2.5 Completion and return to planning

Report the approved task, completed work, affected files including removals, commands executed, dependency changes, validation and test results, acceptance status, deviations, outstanding issues, limitations and recommended next steps. Distinguish verified results from expectations. Identify checks that were skipped or unavailable and explain why.

Return to Planning Mode after completion, a pause or a blocker. These rules persist across sessions. Any change to this document requires explicit owner approval.

## 3. Architecture guidelines

### 3.1 Boundaries

Use a modular monolith with a single deployable Python application and a reusable `src/transferiq/` package. Keep responsibilities separate.

| Area | Responsibility |
|---|---|
| Entry point and pages | Navigation, session state, filters and orchestration |
| Presentation and visualization | Reusable components, formatting and Plotly figures |
| Analytics | Deterministic calculations on validated inputs |
| Transformation | Canonical types, units, value states and analytical views |
| Validation | Schema, grain, integrity and reconciliation |
| Data access | Read approved sources and metadata, identify releases |
| Shared models and configuration | Typed contracts, settings and logging |

Pages call analytics and pass prepared results to visualization functions. Keep Streamlit imports and session state outside analytics. Pass filters explicitly. Do not read workbooks inside charts or duplicate calculations across pages. Avoid circular dependencies. Keep models independent of presentation.

Prefer focused functions and composition. Use classes when they simplify a real responsibility. Avoid speculative repositories, inheritance hierarchies, service frameworks, factories, separate APIs and distributed infrastructure. Start with Pandas and in-memory caching. Require demonstrated need and approval before introducing DuckDB, another database, alternative engines, queues, container orchestration or AI frameworks.

### 3.2 Architecture documentation

Follow approved architecture documents when available. The planned root `architecture/` directory contains `README.md`, `system-context.md`, `application-components.md`, `data-flow.md`, `logical-data-model.md`, `deployment-architecture.md`, `future-agentic-ai-architecture.md` and `architecture-decisions.md`. Verify actual project state before relying on a proposed feature.

Document significant decisions and consequences. Stop and discuss conflicts with accepted decisions before changing implementation.

### 3.3 Future AI

Keep analytical functions reusable by dashboards, tests, reports and future approved tools. Transfer analytics, clinical outcomes, health equity, facility intelligence, data quality and reporting agents are future concepts. Ground future numerical responses in validated services. Enforce typed inputs, source attribution, suppression, clinical limits and human review of external reports. No agent installation, model connection or external data transmission is authorized by this design.

## 4. Python development standards

- Follow PEP 8 and PEP 257. Use Ruff for formatting, import organization and linting. Prefer four spaces, UTF-8, double quotes and an 88-character line width.
- Use descriptive `snake_case` for packages, modules, functions, variables and parameters, `PascalCase` for classes and exceptions, and `UPPER_SNAKE_CASE` for constants. Use meaningful predicates such as `is_suppressed`, `has_missing_values` and `can_export`. Prefix test files and functions with `test_`.
- Group standard library, third-party and local imports. Prefer absolute application imports. Avoid wildcard imports, path manipulation and unused dependencies.
- Write small, readable, single-responsibility functions with explicit inputs, predictable outputs and minimal side effects. Centralize shared formulas. Avoid premature optimization, deep nesting and mutable global state. Do not unexpectedly mutate caller-owned or cached DataFrames.
- Use modern type annotations for public inputs, returns, filters, analytical interfaces, configuration and validation models. Prefer dataclasses where suitable. Limit `Any` and justify narrow type suppressions. Use Mypy progressively and runtime validation for DataFrame contents.
- Write meaningful Google-style docstrings for public modules, functions and important transformations. Document units, populations, denominators, return values, exceptions and clinical assumptions. Explain unusual decisions in comments.
- Use `pathlib` and project-relative settings independent of the launch directory. Centralize filenames, thresholds, unit mappings, defaults and suppression labels. Avoid unexplained literals and hardcoded workstation paths.
- Catch specific exceptions where recovery is possible. Distinguish source, schema, integrity, analytics, configuration and selection failures. Preserve exception context. Never silently catch failures or return fabricated defaults. Log unexpected boundary failures and show a safe message.
- Configure standard logging centrally. Use DEBUG for diagnostics, INFO for successful operations, WARNING for recoverable limitations, ERROR for failures and CRITICAL for startup failure. Prefer named loggers over print statements.
- Configure Ruff and Mypy in `pyproject.toml`. Review automatic fixes separately. Document justified exceptions and avoid blanket suppression of legitimate findings.

## 5. Dependency and environment management

Use uv exclusively for project initialization, runtime selection, environment management, dependency changes, synchronization and project commands. Do not install dependencies globally or manage them with pip, Poetry, Pipenv or Conda.

Maintain dependencies and tool settings in `pyproject.toml`, the Python selection in `.python-version` and the exact resolution in `uv.lock`. Keep `.venv/` local and disposable. Let uv maintain the lockfile and include it in an authorized commit. Avoid duplicate dependency specifications unless required by an approved deployment.

Before adding, removing or upgrading dependencies, explain the problem, existing alternatives including the standard library, compatibility, licensing, security, transitive impact, maintenance implications and affected files. Obtain approval. Separate runtime and development dependencies.

Reference commands below require approved scope. Even `uv run` can synchronize an environment.

| Operation | Command convention |
|---|---|
| Initialize | `uv init` |
| Check resolution and synchronize | `uv lock --check`, `uv sync --locked` |
| Change dependencies | `uv add PACKAGE`, `uv add --dev PACKAGE`, `uv remove PACKAGE` |
| Run application | `uv run --locked streamlit run app.py --server.address=127.0.0.1` |
| Run tests | `uv run --locked pytest` |
| Verify style | `uv run --locked ruff check .`, `uv run --locked ruff format --check .` |
| Apply approved formatting | `uv run --locked ruff format .` |
| Check types | `uv run --locked mypy src` |

Verify recreation from approved source, Python selection, lockfile, documented data and settings during authorized QA. Do not rely on undocumented global packages.

## 6. Data handling standards

### 6.1 Source integrity and schema

Treat raw sources as immutable. Do not edit, replace, delete, rename or move them, or alter dictionaries, without explicit approval for that specific operation. Transform in memory or in an approved processed location. Preserve published terminology, original values, metadata and provenance.

Verify required files, `Sheet1`, headers, observed types, keys, units and suppression labels. Reject incompatible changes visibly. Preserve mappings from source names to the [canonical fields](docs/data-dictionary.md).

| Workbook | Required fields | Analytical grain per release |
|---|---|---|
| Encounters | Category, Subcategory, MDC_DESC, TransferPercent, TransferCount | Category × Subcategory × MDC |
| Locations | Oshpd_Id9, Facility_Name, MDC_DESC, Count | Receiving facility ID × MDC |
| Outcomes | MDC_DESC, Outcome, Value | MDC × outcome measure |

Keep facts independent. Add release identity to keys when supporting multiple releases. These are aggregate observations. Never infer individual records.

### 6.2 Value states and units

- Preserve a reported positive count, explicit zero, suppressed count, missing field, unavailable observation and structurally inapplicable field as distinct states.
- Preserve the exact text `Less than 11`. Use a nullable integer and explicit status for the analytical count. A published rate may remain visible with a small-count caveat.
- Never estimate, reverse-engineer or replace suppressed counts with zero. Never treat absent cells as reported zero. Reject unrecognized count text. Mark incomplete aggregates as published partial results with omissions or withhold them.
- Preserve TransferPercent as a proportion. Validate mortality and AMA values as percentage points and divide by 100 exactly once. Preserve median LOS in days, including fractional days. Keep raw values for audit.
- Retain available precision through calculations and ranking. Round at display according to the methodology. Identify percentage-point differences explicitly.

### 6.3 Populations and disclosure

Use the 25 published named MDC descriptions as the shared clinical dimension. Retain the original description behind any abbreviated label. Reserve `mdc_code` for verified official codes. The Overall value in MDC_DESC is a rollup, never a twenty-sixth diagnosis.

For clinical volume, use Category Overall with named MDCs. Its blank Subcategory is expected. For comparisons across all diagnoses use one demographic Category and MDC_DESC Overall. For within-MDC comparisons use one demographic Category and one named MDC. Age, Sex, Race, Payer and Language overlap. Never sum across these dimensions or infer their joint distributions. Keep Other/Unknown distinct by dimension. Leave the missing Age 65+ pregnancy observation unavailable.

Treat Oshpd_Id9 as a string identifier. Aggregate facility volume by ID. The current Locations release reports at least 25 transfers per published facility-MDC combination. Only 14 MDCs are represented. Label activity as published, disclose incomplete coverage and limit HHI and concentration measures to the applicable reporting population.

### 6.4 Relationships and denominators

Validate keys, expected join cardinality, row counts and relevant totals before and after joins. Fail on unexpected multiplication.

- Join overall named MDC demand one-to-one to outcomes pivoted by MDC.
- Aggregate facility activity by MDC before a left join with at most one match per clinical row. Preserve unmatched rows as unavailable.
- Join facility, demographic and MDC dimensions using compatible many-to-one relationships.
- Never join raw facts on MDC_DESC alone. Do not propagate aggregate outcomes to facilities or demographic groups.

Document each KPI's source, grain, eligible records, numerator, denominator, formula, unit, filters, missingness and clinical limitations. Calculate reference populations before top-N display filtering. Distinguish statewide and selection-specific shares.

Never average rates for a statewide rate, sum unrelated percentages, pool outcomes without validated denominators, average medians for overall LOS or reconstruct exact events from rounded percentages. Missing or zero denominators make metrics unavailable.

### 6.5 Reconciliation and traceability

The named MDC total of 37,439 differs from the Age, Payer, Race and Language summaries of 37,709. The Sex summary is 37,708. Preserve and disclose the unexplained 270-transfer difference. Do not add balancing categories. Calculate Pareto and named MDC contribution from eligible overall clinical rows.

Published facility counts total 22,798. The 60.9% facility-to-encounter ratio is a descriptive comparison with uncertain population equivalence. Do not assign the entire difference to a single cause.

Trace every result and export to release, source fields, transformations, filters, population, denominator and limitations. Maintain fingerprints or equivalent release identification. Document changes to derived fields and formulas.

## 7. Clinical analytics safeguards

- Present TransferIQ as a retrospective research and operational analytics tool. Never use it for real-time clinical decisions, treatment recommendations or individual risk prediction.
- Describe associations and questions for further investigation. Do not claim that transfers, payer, demographic traits or hospital characteristics caused observed outcomes or demonstrate treatment effectiveness.
- Unadjusted mortality cannot establish hospital quality. Never rank hospitals on MDC outcomes. Severity, comorbidities, clinical complexity, urgency, capabilities, treatment and preferences are unmeasured.
- Do not reconstruct patient identities, diagnoses, personal outcomes or transfer probabilities.
- Never infer sending hospitals, routes, acceptance or refusal rates, bed availability, capacity or absent clinical capabilities from receiving activity.
- Preserve demographic terminology. Do not silently merge groups or conclude discrimination, unmet need or inappropriate care from unadjusted differences. Disclose missing geographic, socioeconomic, joint demographic and clinical context.
- Do not infer trends or forecast from a single year. Longitudinal analysis requires enough validated comparable releases, consistent populations, review of publication changes and approved methods.
- Avoid unsupported significance tests, confidence intervals and false precision. Label exploratory thresholds as descriptive.
- Place relevant caveats alongside results, including historical coverage, aggregated observations, suppressed counts, incomplete facility reporting, unavailable denominators, reconciliation differences and unadjusted outcomes.

## 8. Streamlit development standards

Keep dashboard pages lightweight. Coordinate validated services, session state and reusable navigation, headers, filters, KPI cards, charts, tables, exports and limitation notices. Do not embed workbook parsing or duplicate analytical formulas in pages. Use the approved multipage approach. Only expose implemented functionality.

Validate context-sensitive selections, clear stale values, support reset and explain filter scope. A facility selection cannot change statewide mortality. Reject unsupported combinations of demographic filters. Keep per-user state out of shared caches.

Cache trusted validated sources, transformations and stable views at the application boundary. Invalidate on relevant source fingerprints, configuration and processing changes. Avoid unnecessary caching and unsafe serialization. Keep core functions usable without Streamlit.

Use Plotly with consistent colors, units, axes, ordering, precision, legends and hover labels. Provide full clinical descriptions, readable contrast, descriptive controls, accessible tables and responsive layouts. Use text or symbols alongside color. Avoid misleading scales, unsupported relationships, fragile CSS and red/green judgments on unadjusted outcomes.

Provide loading, success, empty, unavailable, suppressed, warning and error states. Disable affected analytics on validation failure while preserving independent verified functionality. Never render a failed calculation as zero.

Expose metric definitions, sources, period, units, filters, denominators and caveats. Distinguish published from derived measures. Export the selected population with documented units, original terminology, release context, filters and value statuses. Protect spreadsheet users against formula interpretation in text. Exclude unnecessary internal fields.

## 9. Testing requirements

### 9.1 Required behavior

Use pytest with deterministic, isolated fixtures. Keep synthetic examples confined to tests. Use temporary locations for generated workbooks and exports. Avoid live services and order dependence. Test normal, missing, boundary and invalid cases alongside approved work.

| Suite | Required evidence |
|---|---|
| Unit | Counts, rates, percentage conversions, contributions, ranking ties, Pareto, facility concentration and HHI when implemented, outcomes, demographic gaps, filtering and rounding |
| Ingestion and validation | Missing workbooks, sheets and columns, wrong types, unexpected categories, invalid ranges, fractional or negative counts, duplicate keys and empty inputs |
| Transformation | Preserved raw values and IDs, nullable integers, zero vs suppression, structural blanks, normalization, MDC matching and outcome pivot |
| Integrity | No double-counting, correct denominators, safe cardinality, preservation of unavailable observations, filter independence and unchanged source totals |
| Integration | Excel through validated model, analytics through Plotly, quality reports, selected populations and CSV exports |
| UI | Streamlit AppTest startup, pages, navigation, filters, reset, warnings, missing sources and empty selections. Inspect browser rendering and downloads separately |
| Regression | Compare actual published inputs to independently verified expectations |

### 9.2 Release-specific checks

| 2021 check | Expected |
|---|---|
| Encounter / location / outcome rows | 544 / 343 / 75 |
| Named MDCs / published location MDCs / receiving IDs | 25 / 14 / 112 |
| Suppressed encounter counts / reported zero counts | 101 / 26 |
| Named MDC transfer total / published facility count sum | 37,439 / 22,798 |
| Age, Payer, Race and Language summaries / Sex summary | 37,709 each / 37,708 |
| Named MDC difference from most demographic summaries | 270 |
| Circulatory transfers / top three transfers | 9,468 / 20,269 |
| Highest mortality / AMA / median LOS | 19.7% / 11.6% / 29 days |
| Outcome measures per MDC / duplicate analytical keys | 3 / 0 |

Use the complete [release register and quality commands](docs/testing-strategy.md). Use exact counts, explicit tolerances for floating-point calculations and separate display assertions.

Never change expected values merely to pass tests. Investigate sources, code, joins, filters and rounding. Preserve failure evidence and obtain approval for legitimate baseline revisions. Retain historical expectations. Never conceal failures by deleting tests, weakening assertions or silently skipping checks.

### 9.3 Quality gates

Run applicable approved pytest, Ruff, Mypy, validation, regression and smoke checks. Require at least 85% combined statement and branch coverage independently for analytics, transformation and validation once implemented. Follow the testing strategy for other thresholds. Overall coverage cannot compensate for missing clinical safeguards. Report every unexecuted required check.

Documentation-only tasks require content and reference verification. Do not initialize environments or run unrelated Python checks for them.

## 10. Security and privacy

Never commit credentials, tokens, certificates or secrets. Use environment variables or approved secret management. Exclude sensitive values from logs, exports, documentation and error messages.

Do not introduce protected health information, patient identifiers, identifiable dates or private clinical records. Do not attempt re-identification. Preserve disclosure controls. Do not claim regulatory compliance without formal assessment.

Validate user inputs and restrict paths to approved locations. If uploads are approved, check type, size, structure and schema. Treat content as untrusted. Avoid executing embedded content, arbitrary Python or shell commands, unsafe deserialization, untrusted HTML, uncontrolled network calls and unrestricted queries.

Limit dependencies to justified requirements. Review maintenance, licensing, compatibility and transitive security impact. Do not automatically upgrade packages.

Obtain authorization before transmitting project data, source files, results or user information to AI providers, databases, storage or reporting services. Public reference research does not authorize uploads. Review HCAI licensing and redistribution terms before publication.

Keep development access local by default. Future hosting requires review of authentication, authorization, encryption, storage, retention, session isolation, logging, monitoring and organizational obligations.

## 11. Documentation standards

Maintain the root README when approved, including objectives, actual features, prerequisites, uv workflow, inputs, launch, tests, dashboards, architecture links, limitations and attribution. Label planned capabilities clearly.

Maintain the approved architecture folder with purpose, scope, Mermaid diagrams, component responsibilities, rationale, assumptions, limitations, decisions and cross-links. Check rendering when available and distinguish text review from actual rendering.

Keep the dictionary current with source and canonical names, types, units, valid domains, status handling, transformations, grain and relationships. Keep metric definitions synchronized with production calculations and tests, including precision, denominators and interpretation.

Record significant decisions with ID, title, status, context, alternatives, rationale, consequences and reconsideration criteria. Preserve decision history. Include necessary documentation updates in approval plans. Request additional scope when necessary.

## 12. Git and change management

Make small, focused, reviewable changes. Inspect existing work first. Preserve unrelated user modifications. Never delete, overwrite, rename or move user files without explicit authorization. Do not reformat unrelated files, discard edits or clean the workspace with destructive Git operations.

Read-only Git inspection is permitted during planning. Explicit authorization is required to initialize Git, stage, commit, push, create or delete branches, merge, rebase, rewrite history, reset, discard changes or modify remotes. Implementation approval alone grants none of these permissions.

When authorized, review intended changes, include relevant tests and documentation and write meaningful commit messages. Exclude virtual environments, caches, coverage artifacts, builds, logs, temporary Excel files, secrets, local IDE configuration and regenerable data. Include `uv.lock` in authorized version control. Review dataset redistribution permissions.

Inspect conflicts without changing them, explain material impacts and request clarification. Disclose incidental modifications and all affected files.

## 13. Definition of Done

Evaluate only requirements applicable to the approved task. A task is complete when all applicable criteria are satisfied.

- [ ] Explicit authorization covers all changes. Approved requirements are met and unrelated work is preserved.
- [ ] Implementation follows the approved architecture. Business logic is reusable and significant decisions are documented.
- [ ] Code is readable, typed and documented with appropriate exception handling and logging. Ruff formatting, linting and configured Mypy checks pass.
- [ ] Relevant unit, integration, regression, coverage and application checks pass. Tests cover boundaries and missingness without unjustified expectation changes.
- [ ] Source integrity, schemas, grain, joins, denominators, suppression and release checks pass. No values were fabricated.
- [ ] Clinical claims are supported. Incomplete coverage, unadjusted outcomes and data limitations are disclosed.
- [ ] Applicable pages render, filters behave consistently, controls are accessible and exports reflect the intended population.
- [ ] Security and privacy controls hold. No unauthorized disclosure, transmission or sensitive logging occurred.
- [ ] Relevant README, architecture, data dictionary, methodology, setup and test guidance are current.
- [ ] The completion report identifies changes, commands, results, unmet criteria, outstanding issues and next steps.

For documentation verify content and references. For setup verify the environment and reproducibility. For data and analytics verify schemas, calculations and regression baselines. For dashboards add interaction and rendering checks. Never expand scope solely to satisfy an unrelated checklist item.

Use **Completed** only when applicable criteria pass. Otherwise state **Partially completed**, **Blocked**, **Awaiting approval** or **Planning**, with reasons. Never claim success for an unexecuted check.

**Return to Planning Mode after every approved task. Wait for explicit authorization before the next implementation phase.**
