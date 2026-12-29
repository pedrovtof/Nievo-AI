---
name: mermaid-sequence-diagram
description: Guidelines and syntax standards for Mermaid sequence diagrams (with autonumber and error paths) for endpoints and background workers.
---

# Mermaid Sequence Diagram (`mermaid-sequence-diagram`)

## Hard Rules
1. **Orchestrate via [documentation.md](../documentation.md)**: Inspect `git diff HEAD`, grep `Documentation/config/docs/`, update only impacted message exchanges/error paths, or create `Documentation/config/docs/api/endpoints/[[resource]].md` / `workers/[[worker-name]].md` and register in `Documentation/config/mkdocs.yml`.
2. **`autonumber` & Explicit Error Paths**: Always start with `sequenceDiagram` + `autonumber`. Never model only the happy path; cover `400`/`401`/`404`/`409` or retry/DLQ branches with `alt ... else ... end`.
3. **MkDocs Safety & Readability**: Use aliases (`participant DB as Postgres DB`), avoid raw HTML brackets/unescaped quotes, match activations (`+`/`-`), and include logging/monitoring on critical error paths when relevant.
4. **Zero `.env` / Secrets**: Never read `.env*` or `mcp_secrets.env` and never include real tokens or credentials.

---

## Syntax Reference
- Participants: `actor Client`, `participant`, `box Layer ... end`
- Arrows: `->>` sync call, `-->>` sync return, `-)` async publish, `--)` async reply; suffix `+` activates, `-` deactivates.
- Control blocks: `alt ... else ... end`, `opt ... end`, `loop ... end`, `critical ... end`, `par ... and ... end`.

```mermaid
sequenceDiagram
    autonumber
    actor Client
    box Application Layer
        participant Controller as UserController
        participant Service as UserService
    end
    box Infrastructure Layer
        participant Repo as UserRepository
        participant DB as Postgres DB
    end

    Client ->>+ Controller: POST /api/v1/users (Token + Payload)
    alt Invalid Token
        Controller -->> Client: 401 Unauthorized
    else Valid Token
        Controller ->>+ Service: register_user(DTO)
        Service ->>+ Repo: find_by_email(email)
        Repo ->>+ DB: SELECT WHERE email = ?
        DB -->>- Repo: Row / None
        Repo -->>- Service: Entity / null
        alt Email Exists
            Service -->> Controller: DomainException
            Controller -->> Client: 409 Conflict
        else Available
            Service ->>+ Repo: create(User)
            Repo -->>- Service: Saved User
            Service -->>- Controller: UserResponseDTO
            Controller -->>- Client: 201 Created
        end
    end
```

*(For background workers/queues: consume via `Broker -)+ Worker: Event`, handle `alt Success / else Retryable Failure` with `Worker -)- Broker: ACK` or `NACK / DLQ`.)*
