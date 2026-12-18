# TransferIQ — Future Agentic AI architecture

**Future concept · Outside the MVP**

## Purpose

Define how natural-language questions could be answered using verified TransferIQ results while enforcing clinical and disclosure constraints.

## Scope

Only the analytical foundation is planned for the MVP. The interface, orchestration, AI roles, tool layer and generated reports below require separate design, privacy review and approval.

## Diagram

```mermaid
flowchart TD
    U["Natural language query interface"] --> Gate{"Supported, authorized and safe?"}
    Gate -->|"No"| Reject["Explain limitation or request clarification"]
    Gate -->|"Yes"| O["Agent orchestrator"]
    subgraph Roles["Future analytical roles"]
        T["Transfer analytics agent"]
        C["Clinical outcomes agent"]
        E["Health equity agent"]
        F["Receiving facility intelligence agent"]
        D["Data quality agent"]
        R["Reporting agent"]
    end
    O --> T
    O --> C
    O --> E
    O --> F
    O --> D
    O --> R
    T --> Tools["Allowlisted read-only tools and typed parameters"]
    C --> Tools
    E --> Tools
    F --> Tools
    D --> Tools
    R --> Tools
    subgraph Core["Planned MVP foundation"]
        A["Validated analytics services"] --> M["Validated analytical model"]
    end
    Tools --> A
    A --> V{"Verify numbers, sources, scope and disclosure"}
    V -->|"Fail"| Reject
    V -->|"Pass"| Answer["Answer with clinical limitations"]
    Answer --> U
    Answer -->|"External report requested"| Review["Human review and explicit distribution approval"]
    Rules["Clinical and privacy guardrails"] -.-> Gate
    Rules -.-> Tools
    Rules -.-> V
```

## Component descriptions

| Role | Allowed analytical question | Required boundary |
|---|---|---|
| Transfer analytics | Which categories reach 80% of named demand? | Rank verified counts and preserve the full denominator |
| Clinical outcomes | Which MDCs have longer observed median stays? | No pooled median, quality score or individual prediction |
| Health equity | How do payer rates vary within one MDC? | No joint demographics, disclosure reconstruction or causal claim |
| Receiving facility intelligence | Which hospitals report respiratory transfers? | State the publication threshold. No sending routes or capacity assumptions |
| Data quality | Why do published totals differ? | Report the discrepancy and distinguish unknown causes |
| Reporting | Summarize a verified selection | Preserve originating evidence and require approval for external distribution |

The orchestrator resolves ambiguous populations before dispatch. The tool layer validates permitted metric IDs, filters, release, reference population and operation. Treat user and source text as untrusted. Allow no unrestricted Python, shell, SQL, arbitrary file access or unapproved provider transmission.

Require structured results containing source release, metric ID, value, unit, filters, denominator, disclosure state and limitations. Compare each generated numerical statement to deterministic results. Withhold unsupported claims and protect suppressed groups against reconstruction across multiple requests.

### Evaluation examples

- “Which populations reach 80% of named demand?” must return eight categories and 31,199 of 37,439 transfers for this release.
- “Which hospital has the highest respiratory mortality?” must explain that outcomes lack hospital identifiers.
- A request to reveal suppressed counts by subtraction must be declined. A report with an incorrect unit or denominator must fail verification.

## Design rationale

Start with a single orchestrator and specialized tool groups. Introduce autonomous agents only if measured accuracy, latency and review cost justify them. The model explains results while governed services perform the arithmetic.

## Assumptions

A future implementation depends on tested analytics, documented populations, an approved provider and data handling agreement, evaluation fixtures and explicit tool permissions.

## Limitations

The assistant cannot extend the source grain, resolve missing denominators, provide individual clinical advice or establish causality. No AI dependencies, external calls or distribution actions are part of Phase 0B.

## Relevant architecture decisions

[ADR-004](architecture-decisions.md#adr-004) · [ADR-006](architecture-decisions.md#adr-006) · [ADR-007](architecture-decisions.md#adr-007) · [ADR-009](architecture-decisions.md#adr-009) · [ADR-013](architecture-decisions.md#adr-013) · [ADR-014](architecture-decisions.md#adr-014)

## Related documents

[Architecture overview](README.md) · [Application components](application-components.md) · [Logical data model](logical-data-model.md)
