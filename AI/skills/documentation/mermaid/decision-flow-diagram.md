---
name: mermaid-decision-flow
description: Guidelines and syntax standards for Mermaid decision flowcharts (flowchart TD/LR) documenting complex business rules, conditionals, and policy gates.
---

# Mermaid Decision Flow (`mermaid-decision-flow`)

## Hard Rules
1. **Orchestrate via [documentation.md](../documentation.md)**: Inspect `git diff HEAD`, grep `Documentation/config/docs/business-rules/`, update only impacted diamonds/branches, or create `Documentation/config/docs/business-rules/[[policy]]-decision-flow.md` and register in `Documentation/config/mkdocs.yml`.
2. **Labeled Branches & Clean Termination**: Every `{Decision}` diamond must have at least two labeled outgoing paths (`-->|Label|`), and every path must terminate cleanly (`([End: ...])`) or loop to retry.
3. **MkDocs Safety**: Quote edge/node labels containing relational operators or special symbols: `eval -->|"Score >= 750"| approve`.
4. **Zero `.env` / Secrets**: Never read `.env*` or `mcp_secrets.env` and never include real credentials.

---

## Node Types & Reference Pattern
- Start/End: `([Start / End])` | Condition: `{Condition?}` | Action: `[Execute Task]` | Subprocess/API: `[[External Service]]` | DB: `[(Read/Write DB)]` | I/O: `[/Input or Output/]`
- Direction: `flowchart TD` (vertical, default) or `flowchart LR` (horizontal pipeline).

```mermaid
flowchart TD
    start_node(["Start: Apply for Loan"]) --> input_data[/Receive Payload/]
    input_data --> valid{Payload Valid?}
    valid -->|"No"| reject(["End: 400 Validation Error"])
    valid -->|"Yes"| fraud[[Invoke Anti-Fraud Service]]
    fraud --> score{Credit Score Range}
    score -->|"Score >= 750"| approve[Auto-Approved]
    score -->|"600 <= Score < 750"| review[Manual Underwriter Review]
    score -->|"Score < 600"| decline[Declined]
    approve --> db[(Save Decision)] --> done(["End: Loan Issued"])
    review -->|"Approved"| approve
    review -->|"Rejected"| decline
    decline --> db_dec[(Save Decline)] --> closed(["End: Closed"])
```
