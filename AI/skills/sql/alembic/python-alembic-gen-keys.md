---
name: python-alembic-gen-keys
description: Interactive Python Alembic DDL workflow for Primary Key and Foreign Key constraints with idempotent pg_constraint guards, optional FK columns, and ordered downgrade drops.
---

# Python Alembic Primary & Foreign Keys (`python-alembic-gen-keys`)

## Hard Rules
1. **Idempotent Constraint Guards & `<= 63`-Byte Names**:
   - PK: `pk_[[schema]]_[[table]]` | FK: `fk_[[schema]]_[[table]]_[[target_or_role]]` (must be `<= 63` bytes in PostgreSQL).
   - PostgreSQL: wrap `ADD CONSTRAINT` / `DROP CONSTRAINT` in `DO $$ BEGIN IF [NOT] EXISTS (SELECT 1 FROM pg_constraint WHERE conname = '[[name]]' AND connamespace = '[[schema]]'::regnamespace) THEN ... END IF; END $$;` (SQL Server: `sys.key_constraints`/`sys.foreign_keys`; MySQL: `information_schema.table_constraints`).
2. **Dependency Ordering**: When adding an FK column + constraint together, `upgrade()` runs `ADD COLUMN IF NOT EXISTS` **before** `ADD CONSTRAINT`, and `downgrade()` runs `DROP CONSTRAINT` **before** `DROP COLUMN IF EXISTS`.
3. **Never Guess Keys or Cascade Rules**: Always confirm PK/FK columns, target tables, `ON DELETE`/`ON UPDATE` (never silently default to `CASCADE`), supporting FK indexes, and grants with the user.
4. **Zero `.env` Reads**: Never read `.env*` or `mcp_secrets.env` (only `.env-example` / `env-example.txt`).

---

## Execution Protocol

1. **Inspect Alembic Setup**: Read `alembic/env.py` and `alembic/versions/*.py` to get head `down_revision`, exact column types on both source & referenced tables, existing PKs (`contype = 'p'`), and prior sequence grants.
2. **Mandatory Questions**:
   - Target service/`alembic/` path and SGBD (`PostgreSQL` default, `MySQL`, `SQL Server`).
   - Constraint kind (`PK`, `FK`, or both):
     - **PK**: `[[schema]].[[table]]`, single/composite columns, `NOT NULL`/uniqueness verification (`SET NOT NULL` if needed), replacing prior PK if any.
     - **FK**: source `[[schema]].[[table]]([[cols]])` -> target `[[target_schema]].[[target_table]]([[cols]])` (supports same-schema, cross-schema, self-referencing, composite). Verify exact type match (`INT`/`SERIAL`, `BIGINT`/`BIGSERIAL`, `UUID`).
   - **New Column (if missing)**: exact name, SQL type, nullability (`NOT NULL` on populated tables needs `DEFAULT` or two-step backfill), and default.
   - **Referential Actions**: `NO ACTION` (default), `RESTRICT`, `CASCADE`, `SET NULL`, `SET DEFAULT`.
   - **Supporting FK Index** (PostgreSQL does not auto-index FKs — coordinate with [python-alembic-gen-index.md](./python-alembic-gen-index.md)) and **Sequence Grants**.
3. **Draft & Confirm**: Show constraint names, type checks, referential actions, grants, and `downgrade()`; wait for confirmation.
4. **Generate Revision** (`alembic revision -m "create_[[short_snake_case]]_keys"`):
   ```python
   def upgrade() -> None:
       op.execute("""
           DO $$
           BEGIN
               -- If adding FK column together:
               -- ALTER TABLE [[schema]]."[[table]]" ADD COLUMN IF NOT EXISTS [[fk_col]] [[type]];
               IF NOT EXISTS (
                   SELECT 1 FROM pg_constraint
                   WHERE conname = 'pk_[[schema]]_[[table]]' AND connamespace = '[[schema]]'::regnamespace
               ) THEN
                   ALTER TABLE [[schema]]."[[table]]"
                   ADD CONSTRAINT pk_[[schema]]_[[table]] PRIMARY KEY ([[pk_cols]]);
               END IF;

               IF NOT EXISTS (
                   SELECT 1 FROM pg_constraint
                   WHERE conname = 'fk_[[schema]]_[[table]]_[[target]]' AND connamespace = '[[schema]]'::regnamespace
               ) THEN
                   ALTER TABLE [[schema]]."[[table]]"
                   ADD CONSTRAINT fk_[[schema]]_[[table]]_[[target]]
                   FOREIGN KEY ([[fk_col]]) REFERENCES [[target_schema]]."[[target_table]]"([[target_col]])
                   ON DELETE NO ACTION ON UPDATE NO ACTION;
               END IF;
           END $$;
           -- Optional if requested & not yet granted:
           -- GRANT SELECT, USAGE ON ALL SEQUENCES IN SCHEMA [[schema]] TO [[app_role]];
       """)

   def downgrade() -> None:
       op.execute("""
           DO $$
           BEGIN
               IF EXISTS (
                   SELECT 1 FROM pg_constraint
                   WHERE conname = 'fk_[[schema]]_[[table]]_[[target]]' AND connamespace = '[[schema]]'::regnamespace
               ) THEN
                   ALTER TABLE [[schema]]."[[table]]" DROP CONSTRAINT fk_[[schema]]_[[table]]_[[target]];
               END IF;
               -- Drop newly added column AFTER dropping constraint:
               -- ALTER TABLE [[schema]]."[[table]]" DROP COLUMN IF EXISTS [[fk_col]];
               IF EXISTS (
                   SELECT 1 FROM pg_constraint
                   WHERE conname = 'pk_[[schema]]_[[table]]' AND connamespace = '[[schema]]'::regnamespace
               ) THEN
                   ALTER TABLE [[schema]]."[[table]]" DROP CONSTRAINT pk_[[schema]]_[[table]];
               END IF;
           END $$;
           -- REVOKE SELECT, USAGE ON ALL SEQUENCES IN SCHEMA [[schema]] FROM [[app_role]];
       """)
   ```
   *(Quote reserved identifiers like `"transaction"` or `"user"` consistently in both directions.)*
5. **Downstream Sync**: Update DBML `[pk]` and `Ref:` declarations via [diagram.md](../../documentation/dbdiagram/diagram.md) / [documentation.md](../../documentation/documentation.md). Sibling skills: [entity](./python-alembic-gen-entity.md), [index](./python-alembic-gen-index.md), [insert](./python-alembic-gen-insert.md).
