# TransferIQ — Deployment architecture

**Phase 0B · Design reference**

## Purpose

Describe the local development runtime and identify separate decisions required before hosting.

## Scope

The MVP runs on a Windows workstation. The dashed path is an optional future deployment subject to explicit authorization.

## Diagram

```mermaid
flowchart TB
    subgraph Local["MVP · local workstation"]
        Dev["Developer"] --> UV["uv"]
        Specs["pyproject.toml, uv.lock and .python-version"] --> UV
        UV --> Tools["pytest, Ruff, Mypy and Coverage.py"]
        subgraph Env["uv-managed .venv"]
            Py["Python 3.12 baseline"] --> ST["Streamlit runtime"]
            ST --> Cache["In-memory data cache"]
            ST --> PKG["TransferIQ analytics package"]
            PKG --> Lib["Pandas and OpenPyXL"]
            ST --> Plot["Plotly"]
        end
        UV --> Py
        Browser["Local browser"] <-->|"Loopback HTTP"| ST
        Files["Read-only Excel files and metadata"] --> PKG
        ST --> Logs["Sanitized console logs"]
    end
    Specs -.->|"After separate deployment approval"| Build
    subgraph Future["Optional future hosting"]
        Build["Reviewed source and locked environment"] --> Host["Hosted Streamlit runtime"]
        Store["Approved dataset storage"] --> Host
        Users["Authorized users"] <-->|"HTTPS"| Host
        Host --> Monitor["Monitoring and logs"]
    end
```

## Component descriptions

| Component | Responsibility |
|---|---|
| uv | Resolve the selected Python runtime and synchronize a disposable environment from the approved lockfile |
| Project | Keep app.py and the installable src/transferiq package separate from tests and trusted source files |
| Streamlit | Bind locally to 127.0.0.1, maintain per-session filters, serve Plotly views and prepare downloads |
| Data and cache | Resolve project-relative paths under data/, read approved files and invalidate cached views on source or rule changes |
| Developer tools | Run the [quality gates](../docs/testing-strategy.md) against the same locked environment |
| Optional host | Rebuild from reviewed source and dependencies. Provision approved data separately and verify parity with the local release |

Keep the interpreter selection, project metadata and uv-generated lockfile under authorized version control. Exclude .venv, caches, credentials, reports and local logs. Record the tested Python patch version and operating system. Verify locked setup from a clean environment during authorized QA.

### Hosting decision

Evaluate managed Streamlit hosting for a public portfolio after reviewing redistribution terms. Consider a container for an identified portability requirement or an internal host for organizational access controls. Review HTTPS, authentication, authorization, secrets, session isolation, storage, logging, retention and monitoring before any publication. Recheck release baselines and browser behavior in the target environment.

## Design rationale

Local execution limits infrastructure and keeps the supplied workbooks on the workstation. A lockfile and release fingerprints identify software and data inputs independently.

## Assumptions

The selected runtime must be compatible with the dependency lock and hosting platform. The MVP needs no database, cloud credentials or live data feed.

## Limitations

No environment has been provisioned by this documentation. A lockfile alone does not reproduce OS behavior or ensure data parity. Multiuser scalability and organizational compliance remain unverified.

## Relevant architecture decisions

[ADR-002](architecture-decisions.md#adr-002) · [ADR-003](architecture-decisions.md#adr-003) · [ADR-004](architecture-decisions.md#adr-004) · [ADR-008](architecture-decisions.md#adr-008) · [ADR-012](architecture-decisions.md#adr-012) · [ADR-014](architecture-decisions.md#adr-014)

## Related documents

[Architecture overview](README.md) · [Application components](application-components.md) · [Data flow](data-flow.md)
