---
name: dotnet-gen-context
description: "Interactive .NET per-.csproj DB context generator: two-tier DBMS inheritance (abstract mother + concrete instance at [[PROJECT_NAME]].Application/Data/Context/Instances/[[dbms]]/[[instance_name]]/[[database_name]].cs), DI registration, and env-example.txt sync."
---

# .NET Multi-DBMS Database Context Generator (`dotnet-gen-context`)

## Hard Rules
1. **Per-`.csproj` Ownership & Discovery**: Inspect `.slnx`/`.sln`, `*.csproj`, `Data/Context/`, `Startup.cs`/`Program.cs`, and `env-example.txt`/`.env-example` first. Each `.csproj` (host + `[[PROJECT_NAME]].Application`) owns its contexts, `DbSet`s, and DI — never share a monolithic unrelated context. Confirm before coding: `.csproj`/`[[PROJECT_NAME]]`, `[[dbms]]` (`Postgres`/`Redis`/`ClickHouse`/etc.), `[[instance_name]]`, `[[database_name]]`, role (`Origin`/`Replica` if relational), mother reuse vs. creation, and env-var keys.
2. **Two-Tier Inheritance & Paths**:
   - **Mother (`abstract`)**: One per DBMS at `[[PROJECT_NAME]].Application/Data/Context/Base/[[Dbms]]ContextBase.cs` (reuse if present) holding shared connection setup, driver/provider config, `protected virtual` timeouts/retries/TTL/flags read via `DotNetEnv.Env.GetInt`/`GetBool`/`GetString` with explicit default fallbacks when unset (overridable by concrete instances if needed), validation, and EF Core `DbSet<...>` declarations.
   - **Instance (concrete)**: One class per file at `[[PROJECT_NAME]].Application/Data/Context/Instances/[[dbms]]/[[instance_name]]/[[database_name]].cs` (e.g., `Instances/Postgres/Core/{CoreOrigin,CoreReplica}.cs`, `Instances/Redis/Cache/AuthCache.cs`, `Instances/ClickHouse/Analytics/EventsDb.cs`; deviate only for a confirmed existing convention), overriding only env-backed connection parameters via `DotNetEnv.Env.GetString`/`GetInt`/`GetBool`.
3. **DBMS Contracts & DI Lifetimes**:
   - **EF Core (`Postgres`/`SqlServer`/`MySql`)**: `DbContext` base, `UseNpgsql`/`UseSqlServer`/`UseMySql`, `services.AddDbContext<[[DatabaseName]]>()`.
   - **Redis (`StackExchange.Redis`)**: `ConfigurationOptions` + `ExponentialRetry`, `IDatabase Conn`, `services.AddSingleton<[[DatabaseName]]>()`.
   - **ClickHouse (`ClickHouse.Client`/`ClickHouse.Driver`)**: Dapper-compatible `IDbConnection CreateConnection()`, `services.AddScoped<[[DatabaseName]]>()` (or `AddSingleton` if stateless).
4. **Docs & `.env` Safety**: Add XML `<summary>` on every class and public/overridden member. Never read/edit `.env`, `.env.*`, or `mcp_secrets.env`. Record new env-var keys in `env-example.txt`/`.env-example` with empty/placeholder values only; never hardcode credentials, hosts, or passwords.

## Execution Protocol

1. **Discover & Confirm**: Execute Hard Rule 1 before writing code.
2. **Packages**: Check target `.csproj` for needed drivers (`Npgsql.EntityFrameworkCore.PostgreSQL`, `StackExchange.Redis`, `ClickHouse.Client`/`ClickHouse.Driver`, `DotNetEnv`); add only missing ones.
3. **Mother Contexts** (`Base/[[Dbms]]ContextBase.cs`, ns `[[PROJECT_NAME]].Application.Data.Context.Base`):
   ```csharp
   // EF Core (Postgres/SqlServer/MySql)
   public abstract class PostgresContextBase : DbContext {
       private readonly IConfiguration _configuration;
       protected abstract string ConnectionString { get; } // + scoped DbSet<[[Name]]Entity>
       protected PostgresContextBase(DbContextOptions options, IConfiguration configuration) : base(options)
           => _configuration = configuration ?? throw new ArgumentNullException(nameof(configuration));
       protected override void OnConfiguring(DbContextOptionsBuilder b) {
           if (b.IsConfigured) return;
           if (string.IsNullOrEmpty(ConnectionString)) throw new ArgumentException($"[{GetType().Name}][OnConfiguring] Connection string is null or empty.");
           b.UseNpgsql(ConnectionString);
       }
   }
   // Redis
   public abstract class RedisContextBase {
       protected abstract string Host { get; } protected abstract int Port { get; } protected abstract int DatabaseNumber { get; }
       protected virtual int ConnectTimeout => DotNetEnv.Env.GetInt("REDIS_CONNECT_TIMEOUT", 5000);
       protected virtual int SyncTimeout => DotNetEnv.Env.GetInt("REDIS_SYNC_TIMEOUT", 5000);
       protected virtual int AsyncTimeout => DotNetEnv.Env.GetInt("REDIS_ASYNC_TIMEOUT", 5000);
       protected virtual int ConnectRetry => DotNetEnv.Env.GetInt("REDIS_CONNECT_RETRY", 3);
       protected virtual int RetryMinMs => DotNetEnv.Env.GetInt("REDIS_RETRY_MIN_MS", 1000);
       protected virtual int RetryMaxMs => DotNetEnv.Env.GetInt("REDIS_RETRY_MAX_MS", 5000);
       protected virtual bool AbortOnConnectFail => DotNetEnv.Env.GetBool("REDIS_ABORT_ON_CONNECT_FAIL", false);
       protected virtual int DefaultTtl => DotNetEnv.Env.GetInt("REDIS_DEFAULT_TTL", 3600);
       protected IDatabase Conn { get; }
       protected RedisContextBase() => Conn = ConnectSync();
       protected IDatabase ConnectSync() {
           if (string.IsNullOrWhiteSpace(Host)) throw new ArgumentException($"[{GetType().Name}][ConnectSync] Redis host is null or empty.");
           var o = ConfigurationOptions.Parse($"{Host}:{Port}");
           o.ConnectTimeout = ConnectTimeout; o.SyncTimeout = SyncTimeout; o.AsyncTimeout = AsyncTimeout;
           o.ConnectRetry = ConnectRetry; o.ReconnectRetryPolicy = new ExponentialRetry(RetryMinMs, RetryMaxMs); o.AbortOnConnectFail = AbortOnConnectFail;
           return ConnectionMultiplexer.Connect(o).GetDatabase(DatabaseNumber);
       }
   }
   // ClickHouse (adapt API if ClickHouse.Driver is installed)
   public abstract class ClickHouseContextBase {
       protected abstract string ConnectionString { get; }
       public IDbConnection CreateConnection() => string.IsNullOrWhiteSpace(ConnectionString)
           ? throw new ArgumentException($"[{GetType().Name}][CreateConnection] ClickHouse connection string is null or empty.")
           : new ClickHouseConnection(ConnectionString);
   }
   ```
4. **Instance Contexts** (`Instances/[[dbms]]/[[instance_name]]/[[database_name]].cs`, ns `...Data.Context.Instances.[[dbms]].[[instance_name]]`):
   ```csharp
   // Postgres: CoreOrigin (read/write) & CoreReplica (read-only, same shape with *_REPLICA_*)
   public class CoreOrigin : PostgresContextBase {
       protected override string ConnectionString => DotNetEnv.Env.GetString("PGSQL_CORE_ORIGIN_CONNECTION_STRING");
       public CoreOrigin(DbContextOptions<CoreOrigin> o, IConfiguration c) : base(o, c) { }
   }
   // Redis
   public class AuthCache : RedisContextBase {
       protected override string Host => DotNetEnv.Env.GetString("REDIS_AUTH_HOST");
       protected override int Port => DotNetEnv.Env.GetInt("REDIS_AUTH_PORT");
       protected override int DatabaseNumber => DotNetEnv.Env.GetInt("REDIS_AUTH_DB");
   }
   // ClickHouse
   public class EventsDb : ClickHouseContextBase {
       protected override string ConnectionString => DotNetEnv.Env.GetString("CLICKHOUSE_EVENTS_CONNECTION_STRING");
   }
   ```
   *(Include `using`s, full `namespace`, and XML `<summary>` on generated classes and overridden members.)*
5. **DI & Env Sync**: Register concrete contexts in the owning `.csproj`'s `Startup.cs`/`Program.cs` (Rule 3 lifetimes) and add both required instance env-var keys and optional mother tuning env-var keys as placeholders in `env-example.txt`/`.env-example`.
6. **Verify & Handoff**: Run `dotnet build`, then follow [dotnet-gen-entity.md](./dotnet-gen-entity.md) for Entities, Views, `DbSet`s, and Models.
