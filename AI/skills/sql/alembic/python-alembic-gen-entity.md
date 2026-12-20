---
name: python-alembic-gen-entity
description: Interactive Python Alembic DDL workflow for new tables with mandatory audit columns (active, created_at, updated_at), user-confirmed keys/indexes/grants, and reversible downgrade.
---

# Python Alembic Entity & DDL (`python-alembic-gen-entity`)

## Hard Rules
1. **Mandatory Audit Columns on Every Table**: Always include `active` (`BOOLEAN DEFAULT true NOT NULL`), `created_at` (`TIMESTAMP without time zone DEFAULT now() NOT NULL`), and `updated_at` (`TIMESTAMP without time zone DEFAULT now() NOT NULL`) — or SGBD equivalent (`DATETIME DEFAULT CURRENT_TIMESTAMP` / `DATETIME2 DEFAULT GETDATE()`).
2. **Always Question & Confirm Before Generating**: Inspect `alembic.ini`, `alembic/env.py`, and recent `alembic/versions/*.py` (to resolve head `revision` / `down_revision`, schemas, and role grants), ask all missing details, present the complete planned DDL, and **wait for explicit user confirmation**.
3. **Idempotent Raw-SQL & Reversible `downgrade()`**: Use `op.execute(...)` with `CREATE TABLE IF NOT EXISTS`, `CREATE [UNIQUE] INDEX IF NOT EXISTS`, PostgreSQL `DO $$ ... pg_constraint ... END $$;` blocks, deterministic names (`fk_[[schema]]_[[table]]_[[target]]`, `idx_[[schema]]_[[table]]_[[col]]`, `idx_unic_...`), quoted reserved words (`"transaction"`, `"user"`), and ordered `downgrade()` drops.
4. **Zero `.env` Reads**: Never read `.env*` or `mcp_secrets.env` (only `.env-example` / `env-example.txt`).

---

## Execution Protocol

1. **Inspect Alembic Setup**: Locate `alembic.ini`, `alembic/env.py`, and latest revisions in `alembic/versions/` to get `down_revision`, schemas, roles, and conventions.
2. **Mandatory Questions** (for any detail not already provided):
   - Target service/`alembic/` path and SGBD (`PostgreSQL` default, `MySQL`, `SQL Server`).
   - `[[schema]].[[table]]` (`snake_case`), columns/SQL types/lengths/nullability/defaults.
   - PK strategy (`SERIAL`/`BIGSERIAL`/`IDENTITY`/`UUID`/composite), FKs (`schema.table(col)` + `ON DELETE`/`ON UPDATE`), indexes/uniqueness.
   - `GRANT` roles (`USAGE ON SCHEMA`, `SELECT, INSERT, UPDATE` on table, `SELECT, USAGE ON ALL SEQUENCES`).
   - Single revision vs. split revisions (table creation + constraints/indexes).
3. **Draft & Confirm**: Show full SQL (with `active`, `created_at`, `updated_at`), constraints, indexes, grants, and `downgrade()`; wait for confirmation.
4. **Generate Revision** (`alembic revision -m "[[short_snake_case]]"` or matching `script.py.mako`):
   ```python
   # Standard Alembic header: revision, down_revision, branch_labels = None, depends_on = None
   def upgrade() -> None:
       op.execute("""
           CREATE TABLE IF NOT EXISTS [[schema]]."[[table_name]]" (
               id SERIAL PRIMARY KEY,
               name VARCHAR(150) NOT NULL,
               active BOOLEAN DEFAULT true NOT NULL,
               created_at TIMESTAMP without time zone DEFAULT now() NOT NULL,
               updated_at TIMESTAMP without time zone DEFAULT now() NOT NULL
           );
           GRANT USAGE ON SCHEMA [[schema]] TO [[app_role]];
           GRANT SELECT, INSERT, UPDATE ON TABLE [[schema]]."[[table_name]]" TO [[app_role]];
           GRANT SELECT, USAGE ON ALL SEQUENCES IN SCHEMA [[schema]] TO [[app_role]];
       """)

   def downgrade() -> None:
       op.execute('DROP TABLE IF EXISTS "[[schema]]"."[[table_name]]" CASCADE;')
   ```
   *(If splitting constraints/indexes into a second revision, wrap FKs in `DO $$ BEGIN IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'fk_...') THEN ALTER TABLE ... ADD CONSTRAINT ...; END IF; END $$;` and `CREATE INDEX IF NOT EXISTS idx_...`, dropping index + constraint in `downgrade()`.)*
5. **Downstream Sync**: Update DBML schema via [diagram.md](../../documentation/dbdiagram/diagram.md) / [documentation.md](../../documentation/documentation.md), and invoke [dotnet-gen-entity.md](../../programming/dotnet/dotnet-gen-entity.md) if C# Entity/View/Model are needed.
