---
name: mermaid-use-case-diagram
description: Guidelines and syntax standards for UML Use Case diagrams in Mermaid (flowchart LR with actors and system subgraph) for business capabilities.
---

# Mermaid Use Case Diagram (`mermaid-use-case-diagram`)

## Hard Rules
1. **Orchestrate via [documentation.md](../documentation.md)**: Inspect `git diff HEAD`, grep `Documentation/config/docs/business-rules/`, update only impacted use cases/actors/relations, or create `Documentation/config/docs/business-rules/[[feature]]-use-cases.md` and register in `Documentation/config/mkdocs.yml`.
2. **User Goals, Not Technical Steps**: Model business capabilities (`(["Checkout & Place Order"])`), never implementation internals (`(["Execute SQL"])`).
3. **MkDocs Safety**: Quote `<<include>>` and `<<extend>>` edge labels (`|"<<include>>"|`, `|"<<extend>>"|`).
4. **Zero `.env` / Secrets**: Never read `.env*` or `mcp_secrets.env` and never include real credentials.

---

## Syntax Standards & Reference Pattern
- Direction: `flowchart LR` (primary actors left, `subgraph System [...]` center, external actors right).
- Actors outside subgraph: `actor_user["👤 Authenticated Member"]`, `actor_gateway["🏦 Payment Gateway"]`.
- Use Cases (stadium): `uc_checkout(["Checkout & Place Order"])`.
- Relations: `actor --- uc` (association), `uc --> ext_actor` (directed), `uc_a -.->|"<<include>>"| uc_b`, `uc_ext -.->|"<<extend>>"| uc_base`, `actor_admin --|> actor_user` (generalization).

```mermaid
flowchart LR
    actor_user["👤 Member"]
    actor_admin["👤 Admin"]
    actor_gateway["🏦 Payment Gateway"]
    actor_admin --|> actor_user

    subgraph SystemPerimeter ["System: Platform"]
        uc_login(["Sign In"])
        uc_checkout(["Checkout & Place Order"])
        uc_pay(["Process Payment"])
        uc_voucher(["Apply Coupon"])
        uc_audit(["View Audit Logs"])
        uc_checkout -.->|"<<include>>"| uc_login
        uc_checkout -.->|"<<include>>"| uc_pay
        uc_voucher -.->|"<<extend>>"| uc_checkout
    end

    actor_user --- uc_checkout
    uc_pay --> actor_gateway
    actor_admin --- uc_audit
```
