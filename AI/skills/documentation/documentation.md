---
name: documentation-orchestrator
description: Master index for diff-driven updates in Documentation/config/docs/, MkDocs nav registration, Mermaid/DBML diagram dispatch, creation-only Postman MCP sync, and creation-only per-endpoint Locust mass tests.
---

# Documentation Orchestrator (`documentation-orchestrator`)

## Hard Rules
1. **Diff-Driven & Selective**: Never perform blanket rewrites; inspect git diff first and update **only** impacted diagrams/sections or create missing docs.
2. **MkDocs Registration**: Whenever creating a new `.md` file under `Documentation/config/docs/`, register it under `nav:` in `Documentation/config/mkdocs.yml`.
3. **Zero `.env` Reads**: Never read `.env*` or `mcp_secrets.env` (only `.env-example` / `env-example.txt` / `mcp_secrets_example.txt` if needed).
4. **Postman Creation-Only**: Sync changed/new HTTP endpoints via [postman.md](./postman/postman.md) (`LOCAL` env only, 100% non-empty URLs verified read-only, zero HTTP execution).
5. **Locust Creation-Only Mass Tests**: Create/update dedicated per-endpoint Locust mass tests under `[[SERVICE_FOLDER]]/locust/` via [locust.md](./locust/locust.md) (`10 -> +250/5s -> 5,000` over `2.5 min`, contract-, validator-, and DB-compliant random payload generators in `common/generators.py`, zero `locust/__init__.py`, static verification only, zero live execution).

---

## Execution Protocol

1. **Inspect Branch & Diff**:
   ```bash
   git branch --show-current
   git status --short
   git diff HEAD   # or: git diff main...HEAD --name-only
   ```
2. **Dispatch Changed Components to Skills**:
   | Changed Component | Skill | Artifact |
   | :--- | :--- | :--- |
   | Classes, Interfaces, Entities, Services, Repos | [class-diagram.md](./mermaid/class-diagram.md) | Mermaid `classDiagram` |
   | HTTP Endpoints, Controllers, Workers, Cron Jobs | [sequence-diagram.md](./mermaid/sequence-diagram.md) | Mermaid `sequenceDiagram` |
   | HTTP Endpoints (Workspace, `LOCAL`, `cURL`, `/testes/`) | [postman.md](./postman/postman.md) | Postman MCP (creation-only) |
   | HTTP Endpoints (Mass/Load Tests: `10 -> +250/5s -> 5,000` in `2.5m`) | [locust.md](./locust/locust.md) | `[[SERVICE_FOLDER]]/locust/` (creation-only) |
   | DB Migrations, Models, Tables, Keys, Indexes | [diagram.md](./dbdiagram/diagram.md) | DBML / dbdiagram.io |
   | Use Cases, User Journeys, Actor Permissions | [use-case-diagram.md](./mermaid/use-case-diagram.md) | Mermaid `flowchart LR` |
   | Business Logic Trees, Decision Gates, Policies | [decision-flow-diagram.md](./mermaid/decision-flow-diagram.md) | Mermaid `flowchart TD` |
3. **Search Existing References**: `grep -rn "[[SymbolOrRoute]]" Documentation/config/docs/`.
4. **Update or Create**:
   - **Exists**: Read file, update only affected `mermaid` / `dbml` blocks and contracts; leave unrelated diagrams intact.
   - **Missing**: Create doc using the template below under the canonical layout, then add it to `Documentation/config/mkdocs.yml` `nav:`.
5. **Verify**: Valid Mermaid/DBML syntax (no unescaped characters), `mkdocs.yml` nav updated, Postman sync verified read-only (if HTTP endpoints changed), Locust files (including `common/generators.py`) pass static `python3 -m py_compile` with no root `locust/__init__.py` and zero live execution, and zero `.env*` reads.

---

## Canonical Directory Layout & Doc Template

```text
Documentation/config/docs/
├── index.md
├── business-rules/   # [[feature]]-use-cases.md, [[policy]]-decision-flow.md
├── backend/          # architecture/overview.md, domain/[[module]].md
├── api/endpoints/    # [[resource]].md
├── workers/          # [[worker-name]].md
└── database/         # schema.dbml, tables.md
```

**New Doc Template**:
````markdown
# [[Component or Feature Name]]

## 1. Overview
[[Purpose and responsibility.]]

## 2. Architecture & Flow Diagram
```mermaid
...
```

## 3. Specifications & Contracts
- **Endpoints / Methods**: [[contracts]]
- **Error Handling**: [[codes/exceptions]]
- **Related Files**: [[links to Code/]]
````
