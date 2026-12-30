# How NoxForge fits together

[Roadmap](ROADMAP.md) · [Protocol](BENCHMARKS.md) · [Threat boundaries](SECURITY.md)

## Today

```mermaid
flowchart TD
    C["Python CLI"] --> L["Offline commands"]
    C --> S["Server commands"]
    L --> F["Catalog and demo fixtures"]
    L --> R["Read reports locally"]
    S --> O["Ollama native API"]
    S --> V["Local v1 API"]
    O --> T["Model listing and chat"]
    V --> T
    O --> B["Thread sweep"]
    B --> J["Optional JSON export"]
    J --> R
    R --> M["Markdown for manual review"]
```

The Python standard library is enough for the client. A running model server is a separate process owned by the user. The CLI never launches an executable from a model entry or report.

| Command | Input | Network from the CLI | Persistent writes |
|---|---|---|---|
| doctor | Local system information and bundled paths | None | None requested |
| demo, catalog | Bundled files | None | None requested |
| summary, compare, import-llama | User-selected JSON | None | None requested |
| models | Server selection | IPv4 loopback | None requested |
| chat | Model ID, turns and optional text | IPv4 loopback | No client-side transcript |
| bench | Fixed prompt and settings | IPv4 loopback | New report only with --out |

Terminal scrollback, shell history, filesystem access records, other software and runtime logs are outside this boundary.

## Proposed architecture

Keep each new capability independently testable. These are design constraints for future work.

| Component | Responsibility | Failure behavior |
|---|---|---|
| Engine adapter | Declare listing, chat, vision, streaming and supported metrics separately | Disable unsupported controls and show a reason |
| Experiment runner | Pin workload, record requested and observed settings, enforce memory and time budgets | Keep partial runs separate and restore the previous profile |
| Library manifest | Store relative paths, upstream revision, artifact digest, license, byte size and required sidecars | Mark missing or mismatched content unavailable |
| Local search | Index selected sources, keep citations tied to version and page, allow deletion | Return a source-only result when a model cannot fit |
| Router | Apply privacy constraints, task requirements and measured host profiles before ranking candidates | Ask for a manual choice if evidence is weak |
| Community archive | Validate opt-in reports as data, preserve provenance and individual runs | Quarantine unknown formats and never apply imported settings automatically |

### Example decision on a portable SSD

A user requests an explanation of a network diagram. Require an engine that accepts images and the correct vision component. Exclude cloud-dependent options in offline mode. Check host memory with context and working buffers included. Prefer measured profiles for that host, then show the proposed choice and alternatives. If no model fits, offer document extraction or a manual choice. Never silently send the file elsewhere.

### Evidence levels

1. **Catalog candidate** — a family or tool worth evaluating.
2. **Protocol tested** — a simulated server exercises the client contract.
3. **Hardware reported** — a contributor provides a versioned run and limitations.
4. **Independently reproduced** — another run verifies the same claim under described conditions.

A level belongs to a specific capability and configuration. Text chat evidence does not establish image support or model quality.
