---
name: mermaid-class-diagram
description: Guidelines and syntax standards for creating and updating Mermaid class diagrams for backend classes, entities, interfaces, and services.
---

# Mermaid Class Diagram (`mermaid-class-diagram`)

## Hard Rules
1. **Orchestrate via [documentation.md](../documentation.md)**: Inspect `git diff HEAD`, grep `Documentation/config/docs/`, update only impacted classes/members/relations, or create `Documentation/config/docs/backend/domain/[[module]].md` (or `backend/architecture/`) and register in `Documentation/config/mkdocs.yml`.
2. **Bounded Scope & Fidelity**: Split diagrams by bounded context/feature (never one monolith). Match exact code names, types, visibilities, and SOLID/DIP abstractions.
3. **MkDocs Safety**: Never use HTML tags (`<br>`, `<b>`) inside labels; quote labels with special characters (`id["Label (Extra)"]`).
4. **Zero `.env` / Secrets**: Never read `.env*` or `mcp_secrets.env` and never include real credentials.

---

## Syntax Standards
- **Stereotypes**: `<<interface>>`, `<<entity>>`, `<<value_object>>`, `<<service>>`, `<<repository>>`, `<<controller>>`.
- **Visibility**: `+` Public, `-` Private, `#` Protected, `~` Package/Internal.
- **Members**: `[visibility][type] [name]` (or `[name]: [type]`) and `` `[visibility][name]([param]: [type]) [return_type]` ``.
- **Relationships** (include multiplicities like `"1" *-- "0..*"` when meaningful):
  - `<|--` Inheritance | `..|>` Implementation | `*--` Composition | `o--` Aggregation | `-->` Association | `..>` Dependency

```mermaid
classDiagram
    direction TB
    class BaseEntity {
        <<entity>>
        +UUID id
        +DateTime created_at
        +DateTime updated_at
    }
    class User {
        <<entity>>
        +String email
        +activate() void
    }
    class IUserRepository {
        <<interface>>
        +find_by_id(id: UUID) User
    }
    class UserService {
        <<service>>
        -IUserRepository user_repo
        +register_user(email: String) User
    }
    class UserController {
        <<controller>>
        -UserService user_service
        +post_register(request: Request) Response
    }
    BaseEntity <|-- User
    IUserRepository <.. UserService : depends on
    UserService <.. UserController : calls
```
