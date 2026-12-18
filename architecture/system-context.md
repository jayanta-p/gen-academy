# TransferIQ — System context

**Phase 0B · Design reference**

## Purpose

Identify who uses TransferIQ, the information it receives and the conclusions users can draw.

## Scope

The boundary includes input checks, descriptive analytics, interactive exploration and local downloads. The publisher performs the underlying record linkage.

## Diagram

```mermaid
flowchart TB
    subgraph People["Intended users"]
        CR["Clinical researchers"]
        HE["Hospital executives"]
        TC["Transfer center administrators"]
        OP["Healthcare operations teams"]
    end
    subgraph Public["HCAI public aggregate data"]
        EN["Encounters"]
        LO["Receiving facility locations"]
        OC["Clinical outcomes"]
        MD["Dictionaries and metadata"]
    end
    subgraph Product["TransferIQ"]
        APP["Streamlit application"]
        AS["Validated analytics services"]
        APP <-->|"Supported filters and results"| AS
    end
    CR -->|"Research questions"| APP
    HE -->|"Demand summaries"| APP
    TC -->|"Receiving activity"| APP
    OP -->|"Planning questions"| APP
    EN --> AS
    LO --> AS
    OC --> AS
    MD --> AS
    APP --> V["Interactive KPIs, charts and tables"]
    APP --> X["Filtered CSV exports"]
    APP --> Q["Quality findings and methodology"]
```

## Component descriptions

| User | Supported question | Output and caveat |
|---|---|---|
| Clinical researcher | How does mortality vary by MDC? | Unadjusted outcomes by category. No facility quality inference |
| Hospital executive | Which categories account for most transfers? | Volume ranks and cumulative share of named MDCs |
| Transfer center administrator | Which hospitals report circulatory transfers? | Published receiving activity with the 25-transfer threshold |
| Operations team | How do published rates vary by expected payer? | One demographic dimension at a time, without causal conclusions |

The [HCAI release](https://hcai.ca.gov/visualizations/acute-care-hospital-transfers-by-major-diagnostic-category-mdc/) supplies 544 encounter summaries, 343 receiving activity rows and 75 outcome observations. These row counts describe the source structure. Users receive measures with release, population, unit and limitations. CSV downloads preserve the same filter scope and value states.

## Design rationale

A shared system boundary makes the same clinical definitions available to executives and researchers. The quality view explains why published totals can differ between pages.

## Assumptions

Inputs are trusted local copies of public California 2021 aggregates. The user roles describe intended audiences, not implemented permissions.

## Limitations

No connection to EHRs, referral systems or live bed management is planned. Sending hospitals, refusals, patient-level risk, facility-specific outcomes and joint demographic comparisons cannot be derived. Do not infer care quality, access barriers or causality.

## Relevant architecture decisions

[ADR-001](architecture-decisions.md#adr-001) · [ADR-002](architecture-decisions.md#adr-002) · [ADR-006](architecture-decisions.md#adr-006) · [ADR-007](architecture-decisions.md#adr-007)

## Related documents

[Architecture overview](README.md) · [Application components](application-components.md) · [Data flow](data-flow.md)
