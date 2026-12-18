# TransferIQ — Application components

**Phase 0B · Design reference**

## Purpose

Assign calculations, user interactions and data checks to components that can be tested independently.

## Scope

The diagram shows calls and supporting dependencies inside one Python application. Arrows point from caller to dependency. Dashed links indicate shared support.

## Diagram

```mermaid
flowchart TB
    subgraph UI["Streamlit presentation"]
        Entry["Entry point and navigation"] --> Pages["Dashboard pages"]
        Pages --> Filters["Session filters"]
        Pages --> Export["CSV export"]
        Pages --> Viz["Plotly charts, KPI cards and tables"]
    end
    Pages --> Analytics["Validated analytics services"]
    Entry --> Cache["Streamlit data cache"]
    Cache --> Pipeline["Data pipeline"]
    Pipeline --> Access["Data access"]
    Access --> Source["Excel workbooks and metadata"]
    Pipeline --> Validate["Schema and integrity validation"]
    Pipeline --> Transform["Data transformation"]
    Pipeline --> Model["Validated analytical model"]
    Analytics --> Model
    Config["Configuration"] -.-> Entry
    Config -.-> Access
    Logging["Standard logging"] -.-> Pipeline
    Logging -.-> Analytics
    Contracts["Typed contracts"] -.-> Validate
    Contracts -.-> Analytics
```

## Component descriptions

| Planned owner | Responsibilities and handoff |
|---|---|
| app.py, pages and UI | Load validated data through the cache, register pages, collect supported filters, pass the same scoped result to visualization and export |
| Visualization | Create testable Plotly figures, format units, render accessible cards and tables with caveats |
| Analytics | Compute demand, facility, outcome and demographic measures. Compose overview results and expose quality findings |
| Models | Define release identity, validation findings, filter contracts and analytical views |
| Transformation | Normalize source types and units, preserve value states and build compatible views |
| Validation | Check source schemas before cleaning, then keys, reconciliation and aggregate integrity after transformation |
| Ingestion | Resolve approved inputs, fingerprint sources and read original Excel headers and metadata |
| Configuration and logging | Supply release settings and safe diagnostics. Keep secrets and raw observations out of logs |

### Page contracts

The Executive Overview combines independently validated summaries. Clinical Transfer Demand uses named MDC rows. Receiving Facilities accepts facility and MDC filters. Clinical Outcomes exposes published MDC measures. Demographics and Equity accepts one dimension and one MDC scope. Data Quality and Methodology exposes findings even if a source fails. A later Clinical Category Explorer can compose these results without joining raw rows.

Each service accepts validated data and explicit selections. Results identify measure, release, unit, applicable denominator, filter scope and warnings. Exporting a table must reuse these values before display rounding.

## Design rationale

Keeping session state at the presentation boundary lets pytest call analytical functions directly. Central formatting prevents percentages from being converted a second time in the UI.

## Assumptions

The planned package is src/transferiq. Modules appear incrementally. Standard dataclasses and functions suffice until a concrete need for richer validation emerges.

## Limitations

No independent backend or job queue is required. Streamlit reruns must not mutate shared data. A failed dependency disables its measures while independent verified pages remain available.

## Relevant architecture decisions

[ADR-001](architecture-decisions.md#adr-001) · [ADR-002](architecture-decisions.md#adr-002) · [ADR-004](architecture-decisions.md#adr-004) · [ADR-008](architecture-decisions.md#adr-008) · [ADR-009](architecture-decisions.md#adr-009) · [ADR-010](architecture-decisions.md#adr-010)

## Related documents

[Architecture overview](README.md) · [Data flow](data-flow.md) · [Logical data model](logical-data-model.md)
