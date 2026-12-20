---
name: python-alembic-gen-index
description: Interactive Python Alembic DDL workflow for indexes (standard, unique, composite, partial, expression, CONCURRENTLY) with deterministic naming and schema-qualified drops.
---

# Python Alembic Index Generator (`python-alembic-gen-index`)

## Hard Rules
1. **Deterministic Naming (`<= 63` Bytes)**:
   - Non-unique: `idx_[[schema]]_[[table]]_[[column_or_purpose]]`
   - Unique: `idx_unic_[[schema]]_[[table]]_[[column_or_purpose]]` (never use `idx_unic_` on non-unique indexes).
2. **Schema-Qualified `downgrade()`**: Always drop every index with `DROP INDEX IF EXISTS [[schema]].[[index_name]];` (omitting `[[schema]].` fails outside `public`).
3. **`CONCURRENTLY` Transaction Rule**: `alembic/env.py` runs inside `context.begin_transaction()`, where PostgreSQL forbids `CONCURRENTLY`. Use standard `CREATE [UNIQUE] INDEX IF NOT EXISTS` by default; only if the user explicitly requests `CONCURRENTLY`, wrap each `CREATE/DROP INDEX CONCURRENTLY` inside `with op.get_context().autocommit_block():` (one statement per `op.execute`).
4. **Never Invent Indexes & Zero `.env` Reads**: Always confirm columns, order, uniqueness, filters, and lock mode. Never read `.env*` or `mcp_secrets.env`.

---

## Execution Protocol

1. **Inspect Alembic Setup**: Read `alembic/env.py` and `alembic/versions/*.py` for head `down_revision`, schemas, columns (including `active`), and existing indexes (avoid duplicates).
2. **Mandatory Questions**:
   - Target service/`alembic/` path and SGBD (`PostgreSQL` default, `MySQL`, `SQL Server`).
   - `[[schema]].[[table]]`, ordered columns `(col_a, col_b)` / `DESC` / `NULLS LAST` / `INCLUDE (...)`.
   - Standard vs `UNIQUE`, access method (`BTREE` default, `GIN`, `GIST`, `HASH`, `BRIN`), expression (e.g. `LOWER("name")`), partial `WHERE` filter (e.g. `WHERE active = true`).
   - Lock mode: standard transactional (default) vs `CONCURRENTLY`.
3. **Draft & Confirm**: Show exact index names, DDL, lock mode, and schema-qualified `DROP INDEX`; wait for confirmation.
4. **Generate Revision** (`alembic revision -m "create_[[short_snake_case]]_indexes"`):
   - Quote reserved identifiers (`"name"`, `"transaction"`, `"user"`).
   - SGBD notes: SQL Server checks `sys.indexes` + `DROP INDEX IF EXISTS ... ON [[schema]].[[table]]`; MySQL checks `information_schema.statistics` + `DROP INDEX ... ON [[schema]].[[table]]`.
   ```python
   def upgrade() -> None:
       op.execute("""
           CREATE INDEX IF NOT EXISTS idx_[[schema]]_[[table]]_[[col]]
               ON [[schema]]."[[table]]" ([[col]]);
           CREATE UNIQUE INDEX IF NOT EXISTS idx_unic_[[schema]]_[[table]]_name_active
               ON [[schema]]."[[table]]" (LOWER("name"))
               WHERE active = true;
       """)
       # Only when CONCURRENTLY explicitly requested:
       # with op.get_context().autocommit_block():
       #     op.execute('CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_... ON [[schema]]."[[table]]" ([[col]]);')

   def downgrade() -> None:
       op.execute("""
           DROP INDEX IF EXISTS [[schema]].idx_unic_[[schema]]_[[table]]_name_active;
           DROP INDEX IF EXISTS [[schema]].idx_[[schema]]_[[table]]_[[col]];
       """)
       # If created CONCURRENTLY, drop CONCURRENTLY inside autocommit_block().
   ```
5. **Downstream Sync**: Update DBML `indexes { ... }` via [diagram.md](../../documentation/dbdiagram/diagram.md) / [documentation.md](../../documentation/documentation.md). Sibling skills: [entity](./python-alembic-gen-entity.md), [keys](./python-alembic-gen-keys.md), [insert](./python-alembic-gen-insert.md).
