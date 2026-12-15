---
name: dotnet-gen-entity
description: Interactive .NET Entity, mandatory Entity-to-View constructor, DbContext/SGBD setup, ORM (single-table) vs Dapper (JOINs) split, and default active = true filtering.
---

# .NET Entity, View & Data Access (`dotnet-gen-entity`)

## Hard Rules
1. **Mandatory Interactive Discovery**: Always ask/confirm **Alembic revision/version**, **table name & schema**, **DB connection**, **SGBD**, and **Model/JOIN needs** before generating code.
2. **Mandatory View with Entity Constructor**: Every Entity **must** have a corresponding `<Name>View` with both a parameterless constructor (for Dapper/serialization) and `public <Name>View(<Name>Entity entity)` plus `[JsonIgnore] public int Records { get; set; }`.
3. **ORM vs Dapper Split**: Single-table CRUD/lookups -> **EF Core ORM** (`*Origin` write, `*Replica` read). Any query with `JOIN`s or window pagination -> **parameterized Dapper SQL** against `_ReplicaDatabase.Database.GetDbConnection()` mapped to `<Name>View` (NEVER `.Include()`, LINQ `.Join()`, or string concatenation).
4. **Default `active = true` Filtering**: Every read query (EF Core and Dapper, including every joined table that has an `active` column) **must** filter `active = true` unless business rules explicitly require `active = false` / unfiltered records.
5. **Zero `.env` Reads**: Never read `.env*` or `mcp_secrets.env`; inspect only `env-example.txt` / `.env-example` for connection variable names.

---

## Execution Protocol

1. **Discover & Inspect Migrations**: Read the target Alembic revision in `<Service>/alembic/versions/` AND scan subsequent revisions in chronological order for any `ALTER TABLE` changes on the same table.
2. **Type Mapping Reference**:
   `SERIAL`/`INT` -> `int` (`"SERIAL"`/`"INT"`) | `BIGSERIAL`/`BIGINT` -> `long` (`"BIGINT"`) | `UUID` -> `Guid` (`"Guid"`/`"UUID"`) | `VARCHAR(n)`/`TEXT` -> `string` (`"VARCHAR(n)"`) | `BOOLEAN` -> `bool` (`"BOOLEAN"`) | `DECIMAL` -> `Decimal` (`"DECIMAL"`) | `TIMESTAMP`/`DATETIME` -> `DateTime` (`"TIMESTAMP"`) | `JSONB`/`JSON` -> `object?`/`string?` (`"JSONB"`).
3. **Create Entity** (`Application/Data/Entities/<Name>Entity.cs`):
   Add XML `<summary>` on class and every property, `[Table("<table>", Schema = "<schema>")]`, `[Key]`, `[JsonPropertyName("snake_case")]`, `[Column("snake_case", TypeName = "<SQL_TYPE>")]`, and mandatory audit properties (`Active`, `CreatedAt`, `UpdatedAt`).
4. **Create View** (`Application/Data/Views/<Name>View.cs`):
   ```csharp
   public class <Name>View
   {
       public <Name>View() { }
       public <Name>View(<Name>Entity entity)
       {
           Id = entity.Id; Name = entity.Name; Active = entity.Active;
           CreatedAt = entity.CreatedAt; UpdatedAt = entity.UpdatedAt;
       }
       [JsonPropertyName("id")] public int Id { get; set; }
       [JsonPropertyName("name")] public string Name { get; set; }
       [JsonPropertyName("active")] public bool Active { get; set; }
       [JsonPropertyName("created_at")] public DateTime CreatedAt { get; set; }
       [JsonPropertyName("updated_at")] public DateTime? UpdatedAt { get; set; }
       [JsonIgnore] public int Records { get; set; }
   }
   ```
5. **Configure DbContext & SGBD**:
   - Add `public DbSet<<Name>Entity> <Name> { get; set; }` to base DbContext (inherited by `*Origin` and `*Replica`).
   - For new connections: load connection string via `DotNetEnv.Env.GetString("<ENV_VAR>")` (document key in `env-example.txt`), configure provider in `OnConfiguring` (`UseNpgsql`, `UseSqlServer`, `UseMySql`, or ClickHouse/Redis context), and register `services.AddDbContext<<ContextClass>>()` in `Startup.cs`.
6. **Create/Update Model** (`Application/Models/<Name>Model.cs` inheriting `<Name>Entity`, injecting `*Origin` & `*Replica`), and register `services.AddScoped<<Name>Model>()` in `Startup.cs`:
   ```csharp
   // Single-table ORM (no JOINs):
   public async Task<<Name>Entity?> GetByIdAsync(int id)
       => await _ReplicaDatabase.<Name>.FirstOrDefaultAsync(x => x.Id == id && x.Active == true);

   // Multi-table JOINs (Dapper + DynamicParameters, active = true on all tables):
   public async Task<(List<<Name>View>, int)> GetPaginatedWithJoinAsync(int page, int pageSize, int userId)
   {
       DynamicParameters p = new();
       p.Add("userId", userId); p.Add("limit", pageSize); p.Add("offset", (page - 1) * pageSize);
       const string sql = @"
           SELECT t.id AS Id, t.name AS Name, t.active AS Active, t.created_at AS CreatedAt, t.updated_at AS UpdatedAt,
                  COUNT(*) OVER() AS Records
           FROM <schema>.<table> t
           INNER JOIN <other_schema>.<other_table> o ON t.other_id = o.id
           WHERE t.user_id = @userId AND t.active = true AND o.active = true
           ORDER BY t.id LIMIT @limit OFFSET @offset";
       var items = (await _ReplicaDatabase.Database.GetDbConnection().QueryAsync<<Name>View>(sql, p)).ToList();
       return (items, items.FirstOrDefault()?.Records ?? 0);
   }
   ```
7. **Verify**: Run `dotnet build`.
