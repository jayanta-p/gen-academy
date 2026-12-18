# TransferIQ — Architecture decisions

**Phase 0B · Design reference**

## Purpose

Record why each design choice exists and what evidence should reopen it.

## Scope

The register describes the planned MVP baseline. ADR-013 is a future proposal. Approval to document the design grants no authority to install, build, deploy or transmit data.

## Diagram

```mermaid
flowchart TD
    A["001 Modular monolith"] --> B["002 Streamlit"]
    A --> C["003 uv"]
    A --> D["004 Python package"]
    A --> E["005 Pandas"]
    B --> H["008 Caching"]
    C --> L["012 Local deployment"]
    D --> I["009 Reusable analytics"]
    E --> F["006 Independent facts"]
    E --> G["007 Source semantics"]
    F --> J["010 Validation"]
    G --> J
    J --> K["011 Regression baselines"]
    I -.-> M["013 Future AI tools"]
    J -.-> M
    A --> N["014 Defer infrastructure"]
```

## Component descriptions

Arrows indicate design dependencies. Each numbered record states the constraint, selected approach, alternative and condition for review. Numbers correspond to the ADR suffix.

### ADR-001

**Modular monolith · MVP design.** One team and one interactive workload favor a single application over microservices. Internal boundaries require review. Reconsider service separation if independent scaling or ownership is demonstrated.

### ADR-002

**Streamlit · MVP design.** Native Python widgets support rapid exploration without a separate web frontend and API. Manage reruns explicitly. Revisit if accessibility or interaction requirements cannot be satisfied.

### ADR-003

**uv environment · MVP design.** Use one managed runtime, project manifest and lockfile instead of parallel package managers. Validate locked recreation. Reconsider runtime selection when maintenance or platform support changes.

### ADR-004

**Installable src package · MVP design.** Separate analytics from the entry script to support imports in tests and future tools. A flat script needs less setup but couples execution to the working directory. Review packaging if multiple independently distributed clients emerge.

### ADR-005

**Pandas · MVP design.** The 962 observations fit in memory. DuckDB adds a query layer without a demonstrated bottleneck. Measure load time, peak memory and interaction latency before reconsidering for larger releases.

### ADR-006

**Independent facts · MVP design.** Different grains make a flattened source join unsafe. Prepare each population separately and assert cardinality before comparison. Review all keys when adding sources or years.

### ADR-007

**Preserve source semantics · MVP design.** Numeric coercion alone loses disclosure information. Carry raw values, statuses and normalized units through exports. Revisit mappings when publisher definitions change.

### ADR-008

**Streamlit data cache · MVP design.** Avoid repeated Excel parsing during reruns. Fingerprint source contents and processing inputs to prevent stale results. Reassess shared caching if inputs become private or session-specific.

### ADR-009

**Reusable analytics · MVP design.** Use explicit parameters and deterministic results instead of formulas in page handlers. The extra interfaces support direct tests. Review contracts when new consumers need additional provenance.

### ADR-010

**Explicit validation · MVP design.** Source-specific rules require more than type inference. Use focused checks for units, labels, keys and relationships. Consider a schema framework if recurring contracts become difficult to maintain.

### ADR-011

**Release regression baselines · MVP design.** Keep independently verified 2021 observations in tests rather than production constants. Known discrepancies stay visible. Review each new release separately and retain historical expectations.

### ADR-012

**Local first · MVP design.** Use loopback access and trusted workbooks on the workstation. Public hosting introduces redistribution and access decisions. Revisit for an approved audience and deployment target.

### ADR-013

**Governed AI tools · Future proposal.** Restrict future questions to approved read-only operations instead of generated code execution. Verification adds review cost. Evaluate only after deterministic analytics, provider approval and safety benchmarks exist.

### ADR-014

**Defer infrastructure · MVP design.** Additional databases, workers and orchestration increase operating cost. Require a measured need, evaluated alternatives and separate approval. Revisit when performance or governance requirements change.

## Design rationale

Use small, reviewable decisions so a change to storage or hosting does not silently change a clinical definition. Record significant revisions with context, alternatives, consequences, approval and a reference to any superseded decision.

## Assumptions

The source inventory and current scope remain applicable. [Project governance](../AGENTS.md) controls authorization and changes.

## Limitations

This register documents intent. Runtime compatibility, performance and quality gates still require implementation evidence.

## Relevant architecture decisions

[ADR-001](#adr-001) · [ADR-006](#adr-006) · [ADR-009](#adr-009) · [ADR-013](#adr-013) · [ADR-014](#adr-014)

## Related documents

[Architecture overview](README.md) · [Application components](application-components.md) · [Logical data model](logical-data-model.md) · [Deployment architecture](deployment-architecture.md) · [Future Agentic AI](future-agentic-ai-architecture.md)
