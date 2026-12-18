# TransferIQ — Architecture overview

**Phase 0B · Design reference**

## Purpose

Use this guide to trace a transfer measure from the published workbooks to a chart or export and to locate the decision that governs each step.

## Scope

The planned MVP is one local Streamlit application for California HCAI 2021 aggregate data. Phase 0B documents the design. It does not initialize the runtime, implement features or authorize deployment.

## Diagram

```mermaid
flowchart LR
    S["HCAI workbooks and metadata"] --> P["Ingest, validate and transform"]
    P --> M["Validated analytical model"]
    M --> A["Validated analytics services"]
    A --> U["Streamlit dashboards"]
    U --> R["Charts, tables and CSV"]
    A -.->|"Future only"| F["Governed AI tools"]
    classDef future fill:#FEF3C7,stroke:#92400E,color:#451A03
    class F future
```

## Component descriptions

| Read in order | Question answered |
|---|---|
| [1. System context](system-context.md) | Who uses TransferIQ and which questions do the data support? |
| [2. Application components](application-components.md) | Which module owns each operation? |
| [3. Data flow](data-flow.md) | How are failures, suppression and stale data handled? |
| [4. Logical data model](logical-data-model.md) | Which observations may be joined or aggregated? |
| [5. Deployment](deployment-architecture.md) | What runs locally and what would hosting require? |
| [6. Future Agentic AI](future-agentic-ai-architecture.md) | How could a future assistant use verified results safely? |
| [7. Decision register](architecture-decisions.md) | Why were these choices made and when should they change? |

### Follow one result

For KPI-006, select the Overall-category row for circulatory disorders, then divide its 9,468 transfers by the 37,439 transfers across 25 named MDCs. Display 25.3% to one decimal. A top-five chart still uses 37,439. The corresponding facility data reports 7,999 transfers across 76 published receiving IDs. That separate population must never replace the clinical numerator.

### Engineering references

Follow [project governance](../AGENTS.md) and [contribution procedures](../CONTRIBUTING.md). Use the [data dictionary](../docs/data-dictionary.md) for fields, [methodology](../docs/analytics-methodology.md) for calculations, [coding standards](../docs/coding-standards.md) for module conventions and [testing strategy](../docs/testing-strategy.md) for verification.

## Design rationale

At 962 aggregate observations, independent in-memory tables keep calculation rules easy to inspect. Each page and export uses the same analytical services. The future AI interface would reuse those services.

## Assumptions

The supplied release and its accompanying dictionaries remain the source of record. Each implementation phase requires explicit approval under AGENTS.md.

## Limitations

The workbooks offer one historical period and different levels of aggregation. No patient pathways, live operations or predictions are available. Future branches in these views describe options only.

## Relevant architecture decisions

[ADR-001](architecture-decisions.md#adr-001) · [ADR-005](architecture-decisions.md#adr-005) · [ADR-006](architecture-decisions.md#adr-006) · [ADR-009](architecture-decisions.md#adr-009) · [ADR-014](architecture-decisions.md#adr-014)

## Related documents

[System context](system-context.md) · [Logical data model](logical-data-model.md) · [Architecture decisions](architecture-decisions.md)
