---
name: dotnet-gen-entity
description: Interactive .NET Entity, mandatory Entity-to-View constructor, DbContext/DBMS setup, EF Core ORM (single-table &&-only / simple IN) vs. parameterized Dapper SQL (JOINs and complex AND/OR queries/updates/deletes) split, and default active = true filtering.
---

# .NET Entity, View & Data Access (`dotnet-gen-entity`)

## Hard Rules
1. **Mandatory Interactive Discovery & Template Resolution**: Always inspect the project first to identify existing `[[WriteDbContext]]` and `[[ReadDbContext]]` (or a single `[[DbContext]]`), base DbContext, and Model conventions. **Whenever any required DbContext or template type does not exist in the project, STOP and ask the user** (name, path, contract, or whether to create it via [dotnet-gen-context.md](./dotnet-gen-context.md)), and always confirm **Alembic revision/version**, **table name & schema**, **DB connection**, **DBMS**, and **Model/JOIN needs** before generating code.
2. **Mandatory View with Entity Constructor**: Every Entity **must** have a corresponding `[[Name]]View` with both a parameterless constructor (for Dapper/serialization) and `public [[Name]]View([[Name]]Entity entity)` plus `[JsonIgnore] public int Records { get; set; }`.
3. **ORM vs. Dapper SQL Split**: Use **EF Core ORM** (`[[ReadDbContext]]` for reads, `[[WriteDbContext]]` for writes, or the confirmed single `[[DbContext]]`) **only** for simple **single-table** CRUD, lookups, `SELECT`, `UPDATE`, or `DELETE` with flat **`&&` (`AND`)** filters — including simple `IN` (`ids.Contains(x.Prop)`) on the same table combined solely with `&&`. Use **parameterized Dapper SQL** (`DynamicParameters`; never string concatenation, `.Include()`, or LINQ `.Join()`) for any **`JOIN`**, window pagination (`COUNT(*) OVER()`), or **complex `SELECT`/`UPDATE`/`DELETE`** — especially **`OR` (`||`)**, grouped `AND`/`OR` predicates (e.g., `&& ((a && list1.Contains(...)) || (b && list2.Contains(...)))`), subqueries/CTEs, or complex `ExecuteUpdateAsync`/`ExecuteDeleteAsync`. Run reads on `_[[readDbContext]].Database.GetDbConnection()` (`QueryAsync<[[Name]]View>`) and complex writes/deletes on `_[[writeDbContext]].Database.GetDbConnection()` (`ExecuteAsync`). For parameterized list filters, use `= ANY(@ids)` on PostgreSQL or `IN @ids` on SQL Server/MySQL.
4. **Default `active = true` Filtering**: Every read query (EF Core and Dapper, including every joined table that has an `active` column) **must** filter `active = true` unless business rules explicitly require `active = false` or unfiltered records.
5. **Zero `.env` Reads**: Never read `.env*` or `mcp_secrets.env`; inspect only `env-example.txt` or `.env-example` for connection variable names.

---

## Execution Protocol

1. **Discover & Inspect Migrations & Contexts**: Inspect existing DbContexts (`[[WriteDbContext]]` / `[[ReadDbContext]]` or single `[[DbContext]]`) and Models first; if any required context does not exist, stop and ask the user (scaffolding the DBMS mother + instance context via [dotnet-gen-context.md](./dotnet-gen-context.md) if confirmed) before generating code. Read the target Alembic revision in `[[Service]]/alembic/versions/` and scan subsequent revisions in chronological order for any `ALTER TABLE` changes on the same table.
2. **Type Mapping Reference**:
   `SERIAL`/`INT` -> `int` (`"SERIAL"`/`"INT"`) | `BIGSERIAL`/`BIGINT` -> `long` (`"BIGINT"`) | `UUID` -> `Guid` (`"UUID"`/`"UNIQUEIDENTIFIER"`) | `VARCHAR(n)`/`TEXT` -> `string` (`"VARCHAR(n)"`) | `BOOLEAN` -> `bool` (`"BOOLEAN"`) | `DECIMAL` -> `decimal` (`"DECIMAL"`) | `TIMESTAMP`/`DATETIME` -> `DateTime` (`"TIMESTAMP"`) | `JSONB`/`JSON` -> `object?`/`string?` (`"JSONB"`).
3. **Create Entity** (`Application/Data/Entities/[[Name]]Entity.cs`):
   Add XML `<summary>` on the class and every property, `[Table("[[table]]", Schema = "[[schema]]")]`, `[Key]`, `[JsonPropertyName("snake_case")]`, `[Column("snake_case", TypeName = "[[SQL_TYPE]]")]`, and mandatory audit properties (`Active`, `CreatedAt`, `UpdatedAt`).
4. **Create View** (`Application/Data/Views/[[Name]]View.cs`):
   ```csharp
   public class [[Name]]View
   {
       public [[Name]]View() { }
       public [[Name]]View([[Name]]Entity entity)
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
5. **Configure DbContext & DBMS**:
   - Add `public DbSet<[[Name]]Entity> [[Name]] { get; set; }` to the base DbContext (inherited by `[[WriteDbContext]]` and `[[ReadDbContext]]`, or to the single `[[DbContext]]` confirmed with the user).
   - For new connections or DBMS instances: use [dotnet-gen-context.md](./dotnet-gen-context.md) to scaffold the abstract DBMS mother context (`Data/Context/Base/[[Dbms]]ContextBase.cs`), concrete instance context (`Data/Context/Instances/[[dbms]]/[[instance_name]]/[[database_name]].cs`), DI registration, and `env-example.txt` entry.
6. **Create/Update Model** (`Application/Models/[[Name]]Model.cs` inheriting `[[Name]]Entity`, injecting `[[WriteDbContext]]` and `[[ReadDbContext]]`, or the confirmed single `[[DbContext]]`), and register `services.AddScoped<[[Name]]Model>()` in `Startup.cs` / `Program.cs`:
   ```csharp
   // Good (EF Core ORM — single-table, flat &&-only; simple IN via ids.Contains(...) allowed when combined only with &&):
   public async Task<List<[[Name]]Entity>> GetActivePendingByUserAsync(int userId, int canceledStatusId, List<int> ids)
       => await _[[readDbContext]].[[Name]]
           .Where(x => x.UserId == userId && x.TransactionStatusId != canceledStatusId && ids.Contains(x.Id) && x.Active == true)
           .ToListAsync();

   // AVOID (complex AND/OR or grouped predicates in EF Core — move to parameterized Dapper SQL):
   // _[[writeDbContext]].[[Name]].Where(x => x.UserId == userId && x.Active == true
   //     && ((x.TypeId == typeA && list1.Contains(x.RefId)) || (x.TypeId == typeB && list2.Contains(x.RefId))))
   //     .ExecuteUpdateAsync(...); // Same applies to complex ExecuteDeleteAsync or LINQ Select with OR/JOIN.

   // Dapper SQL — multi-table JOIN + window pagination (_[[readDbContext]], active = true on all tables):
   public async Task<(List<[[Name]]View>, int)> GetPaginatedWithJoinAsync(int page, int pageSize, int userId)
   {
       DynamicParameters p = new();
       p.Add("userId", userId); p.Add("limit", pageSize); p.Add("offset", (page - 1) * pageSize);
       const string sql = @"
           SELECT t.id AS Id, t.name AS Name, t.active AS Active, t.created_at AS CreatedAt, t.updated_at AS UpdatedAt,
                  COUNT(*) OVER() AS Records
           FROM [[schema]].[[table]] t
           INNER JOIN [[other_schema]].[[other_table]] o ON t.other_id = o.id
           WHERE t.user_id = @userId AND t.active = true AND o.active = true
           ORDER BY t.id LIMIT @limit OFFSET @offset";
       var items = (await _[[readDbContext]].Database.GetDbConnection().QueryAsync<[[Name]]View>(sql, p)).ToList();
       return (items, items.FirstOrDefault()?.Records ?? 0);
   }

   // Dapper SQL — complex UPDATE/DELETE with grouped AND/OR (_[[writeDbContext]]; use `= ANY(@ids)` on PostgreSQL, `IN @ids` on SQL Server/MySQL):
   public async Task<int> DeactivateByGroupedCriteriaAsync(int userId, int typeA, int[] list1, int typeB, int[] list2)
   {
       DynamicParameters p = new();
       p.Add("userId", userId); p.Add("typeA", typeA); p.Add("list1", list1); p.Add("typeB", typeB); p.Add("list2", list2);
       const string sql = @"
           UPDATE [[schema]].[[table]]
           SET active = false, updated_at = NOW()
           WHERE user_id = @userId AND active = true
             AND ((type_id = @typeA AND ref_id = ANY(@list1)) OR (type_id = @typeB AND ref_id = ANY(@list2)))";
       return await _[[writeDbContext]].Database.GetDbConnection().ExecuteAsync(sql, p);
   }
   ```
7. **Verify**: Run `dotnet build`.
