# TransferIQ — Data flow

**Phase 0B · Design reference**

## Purpose

Trace published values through validation, transformations, caching, KPI calculation and reporting.

## Scope

The diagram shows a cache miss for one release. Apply each validation decision to the affected dataset or view. A cache hit reuses verified results and their quality findings.

## Diagram

```mermaid
flowchart TD
    S["Encounters, Locations and Outcomes Excel files"] --> I["Fingerprint inputs and ingest Sheet1"]
    D["Dictionaries and release metadata"] --> I
    I --> V{"Schema and keys valid?"}
    V -->|"No"| Block["Record error and disable dependent results"]
    V -->|"Yes"| C["Clean fields and preserve source values"]
    C --> H["Classify suppression, zero and missingness"]
    H --> T["Transform units and build separate facts"]
    T --> R{"Grain and joins valid?"}
    R -->|"No"| Block
    R -->|"Yes"| M["Validated analytical model"]
    M --> Reconcile["Reconcile published populations"]
    Reconcile --> K["Cache views and findings"]
    Reconcile -->|"Known differences"| Q["Quality report and caveats"]
    Block --> Q
    K --> F["Apply supported analytical filters"]
    F --> A["Calculate KPIs and reference denominators"]
    A --> L["Sort and limit visible rows"]
    L --> P["Visualization and reporting"]
    L --> E["Filtered CSV at analytical precision"]
    Q --> P
    Q --> E
```

## Component descriptions

| Stage | Checks and behavior |
|---|---|
| Ingest | Identify the release, hash file contents, read the named sheet and preserve original columns. Reject unreadable workbooks, empty sheets and missing required columns |
| Validate | Check source domains, nonnegative integral counts, unique keys, required labels and facility ID mappings. Review unexpected categories before publishing dependent results |
| Clean | Retain raw strings. Preserve the 25 structural subcategory blanks. Treat unknown count text as an error |
| Transform | Keep TransferPercent as a proportion. Divide the two outcome percentages by 100 once. Preserve fractional LOS days and facility IDs as text |
| Reconcile | Validate cardinality and totals using the [release register](../docs/testing-strategy.md). Show documented differences as warnings. Investigate new differences before accepting a changed baseline |
| Report | Calculate from eligible rows before top-N display limits. Retain units, applied filters, value states, denominator scope and provenance in downloads |

### Value states

A published 0 stays numeric zero. The 101 “Less than 11” observations retain their raw label and a suppressed status with null analytical count. Preserve a published rate with a small-count warning. An unexpected blank is missing. An absent facility-MDC pair is unavailable. Never fill these with zero or reconstruct a hidden count.

### Cache and failure behavior

Invalidate when a source fingerprint, release, schema, transformation or validation rule changes. Include metadata in the fingerprint set. Keep user filters and downloads session-specific. If Locations fails, withhold facility counts and KPI-002 and show the failure. Verified demand and outcomes may still render. Never serve a stale release as the replacement.

## Design rationale

Separate checks before and after transformation catch both malformed input and aggregation errors. A known discrepancy is retained for interpretation, while duplicate analytical keys block the affected calculation.

## Assumptions

The trusted source files are read-only. Processing and the validated model reside in memory. Reporting uses the same selected result as the dashboard.

## Limitations

No source denominator supports an overall statewide transfer rate. The published location threshold prevents complete receiving coverage. A new release requires independent validation.

## Relevant architecture decisions

[ADR-005](architecture-decisions.md#adr-005) · [ADR-006](architecture-decisions.md#adr-006) · [ADR-007](architecture-decisions.md#adr-007) · [ADR-008](architecture-decisions.md#adr-008) · [ADR-010](architecture-decisions.md#adr-010) · [ADR-011](architecture-decisions.md#adr-011)

## Related documents

[Architecture overview](README.md) · [Application components](application-components.md) · [Logical data model](logical-data-model.md)
