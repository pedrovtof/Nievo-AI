---
name: python-alembic-gen-insert
description: Interactive Python Alembic DML workflow for seed/data inserts with explicit audit values, confirmed idempotency (WHERE NOT EXISTS / verified ON CONFLICT), and FK-safe downgrade cleanup.
---

# Python Alembic Data & Seed Insert (`python-alembic-gen-insert`)

## Hard Rules
1. **Explicit Column List & Audit Values**: Always list columns explicitly and populate `active`, `created_at`, `updated_at` (`true, NOW(), NOW()` in PostgreSQL; `1`/`CURRENT_TIMESTAMP`/`GETDATE()` per SGBD) unless user overrides or `updated_at` is confirmed nullable/defaulted.
2. **Idempotency Guard Verification**: Never emit `ON CONFLICT ([[col]]) DO NOTHING` unless a `UNIQUE` index/constraint on `[[col]]` was verified in `alembic/versions/`. Otherwise use `INSERT INTO ... SELECT ... FROM (VALUES (...)) AS v(...) WHERE NOT EXISTS (...)` or plain multi-row `INSERT`.
3. **FK-Aware Reverse-Order `downgrade()`**: Delete referencing grandchild -> child -> seeded rows using **table-aliased, column-qualified, correlated `EXISTS`** subqueries (e.g., `b."name" IN (...)` and `WHERE a.[[fk]] = b.id`) — never unqualified `name IN (...)` inside `EXISTS`, which breaks if the child table also has a `name` column.
4. **Never Invent Rows & Zero `.env` Reads**: Always confirm table, columns, exact rows, idempotency mode, and cleanup keys. Escape single quotes (`''`) and quote reserved identifiers (`"name"`, `"transaction"`, `"user"`). Never read `.env*` or `mcp_secrets.env`.

---

## Execution Protocol

1. **Inspect Alembic Setup**: Read `alembic/env.py` and `alembic/versions/*.py` for head `down_revision`, exact column types/defaults, verified `UNIQUE` indexes/constraints, and all referencing child/grandchild FKs.
2. **Mandatory Questions**:
   - Target service/`alembic/` path and SGBD (`PostgreSQL` default, `MySQL`, `SQL Server`).
   - `[[schema]].[[table]]`, columns, exact seed rows, audit values (`true, NOW(), NOW()`).
   - Idempotency mode: plain `INSERT`, `WHERE NOT EXISTS`, or `ON CONFLICT` (only if unique key verified).
   - Natural key(s) for `downgrade()` `DELETE` and confirmation to clean up referencing child/grandchild rows.
3. **Draft & Confirm**: Present `INSERT` and FK-ordered `downgrade()` `DELETE` statements; wait for confirmation.
4. **Generate Revision** (`alembic revision -m "insert_[[short_snake_case]]"`):
   ```python
   def upgrade() -> None:
       op.execute("""
           -- Plain multi-row INSERT, or idempotent WHERE NOT EXISTS when no UNIQUE key exists:
           INSERT INTO [[schema]]."[[table]]" ("name", description, active, created_at, updated_at)
           SELECT v."name", v.description, true, NOW(), NOW()
           FROM (VALUES ('[[Val1]]', '[[Desc1]]'), ('[[Val2]]', '[[Desc2]]')) AS v("name", description)
           WHERE NOT EXISTS (
               SELECT 1 FROM [[schema]]."[[table]]" t WHERE t."name" = v."name"
           );
           -- Or ON CONFLICT ("name") DO NOTHING ONLY if a UNIQUE index/constraint on ("name") was verified.
       """)

   def downgrade() -> None:
       op.execute("""
           -- Delete grandchild -> child -> parent in reverse FK order:
           DELETE FROM [[child_schema]]."[[child_table]]" a
           WHERE EXISTS (
               SELECT 1 FROM [[schema]]."[[table]]" b
               WHERE a.[[fk_col]] = b.id AND b."name" IN ('[[Val1]]', '[[Val2]]')
           );
           DELETE FROM [[schema]]."[[table]]" WHERE "name" IN ('[[Val1]]', '[[Val2]]');
       """)
   ```
5. **Sync Docs & Siblings**: Update DBML notes if seeds define fixed enum/lookup semantics ([diagram.md](../../documentation/dbdiagram/diagram.md) / [documentation.md](../../documentation/documentation.md)). Siblings: [entity](./python-alembic-gen-entity.md), [keys](./python-alembic-gen-keys.md), [index](./python-alembic-gen-index.md).
