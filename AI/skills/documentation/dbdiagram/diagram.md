---
name: dbdiagram-database-diagram
description: Guidelines and DBML syntax standards for creating and updating dbdiagram.io database schema diagrams from migrations and models.
---

# dbdiagram.io (DBML) Database Diagram (`dbdiagram-database-diagram`)

## Hard Rules
1. **Sync on Every Schema Change**: Any migration/model change must update `Documentation/config/docs/database/schema.dbml` (and `[[module]].dbml` / `[[module]].md` + `mkdocs.yml` `nav:` if missing).
2. **Selective Updates**: Update only modified tables, columns, indexes, enums, or `Ref:` declarations; preserve untouched tables.
3. **Deterministic Naming & PKs**: Every table requires `[pk]`; use `idx_[[table]]_[[col]]` and `fk_[[table]]_[[target]]` with explicit `delete`/`update` actions.
4. **Zero `.env` / Secrets**: Never read `.env*` or `mcp_secrets.env`, and never put real credentials or sensitive seed values in diagrams.

---

## Execution Protocol
1. Orchestrate via [documentation.md](../documentation.md): inspect `git status` and `git diff HEAD`.
2. Search `Documentation/config/docs/database/` (`grep -rn "Table [[name]]" Documentation/config/docs/`).
3. Update `Documentation/config/docs/database/schema.dbml` (or create `Documentation/config/docs/database/[[module]].md` with a ` ```dbml ` block and register in `Documentation/config/mkdocs.yml`).

---

## DBML Syntax & Reference Pattern
- Columns: lowercase `snake_case`, explicit SQL types, `[pk, increment, not null/null, unique, default: \`now()\`, note: '...']`.
- Relationships: `>` (M:1), `<` (1:M), `-` (1:1), `<>` (M:N), preferring standalone `Ref:`.

```dbml
Project [[project_name]] {
  database_type: 'PostgreSQL'
  Note: 'Schema description'
}

Enum user_status {
  active [note: 'Verified and active']
  deactivated
}

Table users {
  id uuid [pk, default: `gen_random_uuid()`]
  organization_id uuid [not null]
  email varchar(255) [unique, not null]
  status user_status [not null, default: 'active']
  created_at timestamp [not null, default: `now()`]
  updated_at timestamp [not null, default: `now()`]

  indexes {
    organization_id [name: 'idx_users_org_id']
    (organization_id, status) [name: 'idx_users_org_status']
    email [unique, name: 'idx_users_email']
  }
  Note: 'Central user identity table.'
}

Ref fk_users_org: users.organization_id > organizations.id [delete: cascade, update: no action]

TableGroup core_auth {
  organizations
  users
}
```
