# TransferIQ

Hospital Transfer Intelligence Platform for retrospective analysis of California HCAI hospital transfers.

Phase 4 includes the Executive Overview and Data Quality & Methodology pages,
built on the validated analytical services. Dedicated clinical, facility,
outcome and demographic dashboards remain planned.

## Windows setup

Run these commands from the project root in PowerShell with uv installed.
The project pins x64 CPython 3.12.16. On Windows ARM64, the interpreter runs
under x64 emulation to use the published PyArrow wheel required by Streamlit.
The pin is Windows-specific. A different deployment target will need its own
validated Python selection.

```powershell
uv python install cpython-3.12.16-windows-x86_64-none --no-bin
uv lock --check
uv sync --locked
uv run --locked python --version
```

uv creates the isolated .venv and installs the local package, runtime libraries
and development tools from uv.lock. No global package installation is needed.
If a native ARM64 environment already exists, verify its location and contents
before replacing it. Never clear an environment containing user work.

## Launch TransferIQ

From the project root after setup, run:

```powershell
uv run --locked streamlit run app.py --server.headless=true --server.address=127.0.0.1
```

Open the local URL printed in the terminal (normally http://127.0.0.1:8501).
Use Ctrl+C in that terminal to stop the server. Restart after editing imported
Python modules. The app is intended for local use with the supplied public data.

- **Executive Overview** opens with all 25 named diagnostic categories. Choose
  Select categories in the sidebar to focus the charts and tables. Reset
  filters restores the full selection and top ten ranking bars.
- The ranking limit affects the two bar charts only. The scatter, Pareto
  curve, tables and CSVs use all selected rows. Statewide contributions
  always reference the 25 named categories. Facility shares use all reporting
  hospitals in the selected scope. CSV rates and shares are proportions.
- **Data Quality & Methodology** always shows the full release. Review
  validation findings and publication limitations before comparing totals.
  A missing source disables dependent measures. N/A indicates unavailable
  information. Missing facility activity cannot establish zero transfers.

The cache fingerprints the workbooks and release metadata on each rerun.
Increment PROCESSING_VERSION in src/transferiq/ui/cache.py when changing
imported processing rules. User selections and downloads remain session-specific.

## Verify the environment

```powershell
uv run --locked pytest -v
uv run --locked ruff format --check .
uv run --locked ruff check .
uv run --locked mypy src
```

The smoke tests verify the interpreter and imports. The full suite also reads
the original workbooks. Synthetic invalid inputs stay in temporary test folders.

## Ingestion and validation

Use `load_sources()` from `transferiq.ingestion.sources` in the editable checkout.
It reads the project data directory by default or accepts a trusted directory
as a Path. Keep the original filenames and 2021 datapackage.json together.
The loader checks the metadata period, hashes the exact input bytes, reads
Sheet1 with OpenPyXL and preserves original names and values in Pandas.
No processed files are written. The dictionaries document the contracts and
are not runtime inputs.

The returned Report contains the release, SHA-256 fingerprints, validation
findings, diagnostic counts and eligible frames keyed by Source. Check
`report.blocked(source)` and frame availability before use. Errors withhold
affected frames. Invalid release metadata blocks all three. Warnings explain
incomplete demographic groups and the published reconciliation differences.
An absent metric is unavailable. Never substitute zero. The report validates
source observations only. It does not create a joined analytical model.

Run these checks from the project root. Release tests compare against
independent 2021 expectations and must pass before accepting source changes.

```powershell
uv run --locked pytest tests/validation tests/integrity tests/integration
uv run --locked pytest tests/regression -v
uv run --locked coverage run --branch --source=src/transferiq -m pytest
uv run --locked coverage report --show-missing
```

See the [testing strategy](docs/testing-strategy.md) for package coverage gates.

## Use the analytical engine

Pass the result of `load_sources()` to `build_model` in
`transferiq.transformation.analytical_model`. Inspect the release and findings
first. Treat the model's DataFrames as read-only. No transformed files are saved.

| Module under `transferiq.analytics` | Operations |
|---|---|
| overview | `executive_overview` returns quantities, reference denominator and publication ratio |
| demand | `clinical_demand` returns ranks and contribution. `pareto_prefix` finds the first prefix reaching 80% by default |
| facilities | `rank_facilities` and `facility_profile` describe published receiving activity |
| outcomes | `clinical_outcomes` pairs published outcomes with named demand where available |
| demographics | `compare_groups` compares one demographic dimension for one MDC or the overall rollup |
| data_quality | `data_quality` returns disclosure counts, reconciliation differences and validation findings |

`Scope` in `transferiq.models.filters` accepts a tuple of exact named MDC descriptions.
Omit the selection for all categories. An empty tuple intentionally returns
no observations. An unavailable source raises `UnavailableError` for dependent
tables. Overview quantities use None for unavailable measures. For complete
examples see the [release tests](tests/regression/test_analytics_2021.py).

## Data and scope

Keep the original Encounters, Locations and Outcomes workbooks and metadata
in `data/`. The [data dictionary](docs/data-dictionary.md) lists exact filenames.
The [California HCAI publication](https://hcai.ca.gov/visualizations/acute-care-hospital-transfers-by-major-diagnostic-category-mdc/)
describes statewide 2021 aggregate observations. Suppression, incomplete facility
reporting and unadjusted outcomes limit interpretation. The planned platform
supports research and operational analysis only.

See the [architecture](architecture/README.md), [methodology](docs/analytics-methodology.md),
[testing strategy](docs/testing-strategy.md) and [contributor guide](CONTRIBUTING.md).
