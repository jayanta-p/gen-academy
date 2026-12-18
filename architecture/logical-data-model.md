# TransferIQ — Logical data model

**Phase 0B · Design reference**

## Purpose

Preserve the grain of each published population and prevent repeated counts when clinical demand, facility activity and outcomes appear together.

## Scope

This logical fact constellation describes Pandas tables for one release. It specifies analytical relationships without requiring a database. PK marks a unique dimension key and FK a dimension reference. Fact uniqueness is defined below.

## Diagram

```mermaid
erDiagram
    DIM_MDC {
        string mdc_key PK
        string mdc_description
        string mdc_display_name
    }
    DIM_DEMOGRAPHIC_GROUP {
        string demographic_key PK
        string category
        string subcategory
    }
    DIM_FACILITY {
        string receiving_facility_id PK
        string receiving_facility_name
    }
    DIM_OUTCOME_MEASURE {
        string outcome_key PK
        string outcome_measure
        string outcome_unit
    }
    FACT_ENCOUNTERS {
        string release_id
        string demographic_key FK
        string mdc_key FK
        string mdc_scope
        string transfer_count_raw
        int transfer_count
        string count_status
        float transfer_rate
    }
    FACT_FACILITY_ACTIVITY {
        string release_id
        string receiving_facility_id FK
        string mdc_key FK
        int reported_transfer_count
    }
    FACT_CLINICAL_OUTCOMES {
        string release_id
        string mdc_key FK
        string outcome_key FK
        float outcome_value_raw
        float outcome_value
    }
    DIM_MDC o|--o{ FACT_ENCOUNTERS : "classifies named observations"
    DIM_DEMOGRAPHIC_GROUP ||--o{ FACT_ENCOUNTERS : "defines population"
    DIM_MDC ||--o{ FACT_FACILITY_ACTIVITY : "classifies published activity"
    DIM_FACILITY ||--o{ FACT_FACILITY_ACTIVITY : "receives transfers"
    DIM_MDC ||--o{ FACT_CLINICAL_OUTCOMES : "classifies outcomes"
    DIM_OUTCOME_MEASURE ||--o{ FACT_CLINICAL_OUTCOMES : "defines units"
```

## Component descriptions

| Fact | Key within a release | 2021 rows |
|---|---|---:|
| FACT_ENCOUNTERS | Category, Subcategory and MDC_DESC, treating the structural blank as one grouping value | 544 |
| FACT_FACILITY_ACTIVITY | Receiving facility ID and named MDC | 343 |
| FACT_CLINICAL_OUTCOMES | Named MDC and outcome measure | 75 |

Every fact row belongs to one member of each linked dimension except for the optional MDC relationship on encounters. A dimension can have zero or many associated rows. Enforce exactly three distinct outcomes per named MDC for this release. Include release identity in all multi-release keys and joins.

- **DIM_MDC** holds the 25 named descriptions. Internal keys are local mappings. The workbooks supply no official MDC code. Keep the original label even when using abbreviations.
- **DIM_DEMOGRAPHIC_GROUP** holds 21 groups including Overall with a structural blank. Race and Language each have a separate Other/Unknown group. One dimension at a time is supported.
- **DIM_FACILITY** maps 112 receiving IDs to names. Store identifiers as text. Only 14 MDCs have published facility rows.
- **DIM_OUTCOME_MEASURE** distinguishes inpatient mortality and AMA proportions from median length of stay in days. Preserve raw numeric values alongside normalized values.

The raw encounter count may be a number or text. The diagram shows its retained text representation. Keep original typed values at ingestion. Analytical counts are nullable integers with explicit status.

### Route the two Overall labels

| Category | MDC_DESC | Rows | Use |
|---|---|---:|---|
| Overall | Named MDC | 25 | Clinical demand and contribution |
| Demographic | Named MDC | 499 | Within-MDC comparisons |
| Demographic | Overall | 20 | All-MDC subgroup summaries. Set the MDC key to null and mark aggregate scope |

### Safe analytical joins

```mermaid
flowchart TD
    E["FACT_ENCOUNTERS · 544"] --> D["Overall category and named MDC · 25"]
    E --> G["Demographic views · 499 and 20"]
    O["FACT_CLINICAL_OUTCOMES · 75"] --> P["Validate and pivot · 25"]
    L["FACT_FACILITY_ACTIVITY · 343"] --> F["Group by MDC · 14"]
    L --> H["Separate facility profiles"]
    D --> J["Join on MDC one to one · 25"]
    P --> J
    J --> A["Left join at most one facility summary per MDC"]
    F --> A
    A --> V["Clinical summary · 25 rows, 11 unmatched"]
```

1. Verify key uniqueness before pivoting. Reject duplicate outcomes instead of averaging them. Require equal named MDC sets for outcomes and overall demand.
2. Aggregate published counts and distinct IDs by MDC. Reject duplicate facility-MDC rows and unknown MDCs. Left join the summary to clinical demand. Preserve nulls for the 11 unmatched MDCs.
3. Require 25 unique final rows, 37,439 clinical transfers and 22,798 published facility counts. Recalculate distinct hospitals across selected MDCs from facility IDs. Summing distinct counts across MDCs repeats hospitals.
4. Keep subgroup and hospital profiles on their own keys. Never attach aggregate outcomes as hospital or subgroup measures. Never sum rates, average medians or infer pooled mortality.

For circulatory disorders, joining a single demand row to 76 facility rows and three outcomes creates 228 copies. Summing the repeated 9,468 would yield 2,158,704. Treat this multiplication as an integrity failure.

## Design rationale

The model makes clinical category the common comparison axis. It prevents invalid many-to-many joins by requiring unique, independently prepared inputs before facts can be compared.

## Assumptions

The named Overall-category rows define the release-specific reference set. The separate all-MDC demographic summaries are preserved even when totals differ.

## Limitations

Most demographic dimensions sum to 37,709, Sex to 37,708 and named demand to 37,439. The cause is unknown. Missing facility combinations cannot establish zero activity. See [methodology](../docs/analytics-methodology.md) for aggregation limits.

## Relevant architecture decisions

[ADR-005](architecture-decisions.md#adr-005) · [ADR-006](architecture-decisions.md#adr-006) · [ADR-007](architecture-decisions.md#adr-007) · [ADR-010](architecture-decisions.md#adr-010) · [ADR-011](architecture-decisions.md#adr-011)

## Related documents

[Architecture overview](README.md) · [Application components](application-components.md) · [Data flow](data-flow.md)
