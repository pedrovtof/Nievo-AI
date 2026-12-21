---
name: dotnet-gen-context
description: "Interactive .NET per-.csproj DB context generator: two-tier DBMS inheritance (abstract mother + concrete instance at [[PROJECT_NAME]].Application/Data/Context/Instances/[[dbms]]/[[instance_name]]/[[database_name]].cs), DI registration (.NET 8+ keyed singleton IConnectionMultiplexer per Redis instance), and env-example.txt sync."
---

# .NET Multi-DBMS Database Context Generator (`dotnet-gen-context`)

## Hard Rules
1. **Per-`.csproj` Ownership & Discovery**: Inspect `.slnx`/`.sln`, `*.csproj`, `Data/Context/`, `Startup.cs`/`Program.cs`, and `env-example.txt`/`.env-example` first. Each `.csproj` (host + `[[PROJECT_NAME]].Application`) owns its contexts, `DbSet`s, and DI — never share a monolithic unrelated context. Confirm before coding: `.csproj`/`[[PROJECT_NAME]]`, `[[dbms]]` (`Postgres`/`Redis`/`ClickHouse`/etc.), `[[instance_name]]`, `[[database_name]]`, role (`Origin`/`Replica` if relational), mother reuse vs. creation, and env-var keys.
2. **Two-Tier Inheritance & Paths**:
   - **Mother (`abstract`)**: One per DBMS at `[[PROJECT_NAME]].Application/Data/Context/Base/[[Dbms]]ContextBase.cs` (reuse if present) holding shared connection/factory setup, driver/provider config, env-backed timeout/retry/TTL/flag defaults via `DotNetEnv.Env.GetInt`/`GetBool`/`GetString` with explicit fallbacks when unset, validation, and EF Core `DbSet<...>` declarations. Never invoke `abstract`/`virtual` members (`CA2214`) or perform synchronous network I/O inside constructors.
   - **Instance (concrete)**: One class per file at `[[PROJECT_NAME]].Application/Data/Context/Instances/[[dbms]]/[[instance_name]]/[[database_name]].cs` (e.g., `Instances/Postgres/Core/{CoreOrigin,CoreReplica}.cs`, `Instances/Redis/Cache/AuthCache.cs`, `Instances/ClickHouse/Analytics/EventsDb.cs`; deviate only for a confirmed existing convention), overriding only env-backed connection/database parameters via `DotNetEnv.Env.GetString`/`GetInt`/`GetBool` (for Redis: `public const string InstanceKey = "[[instance_name]]";`, `DatabaseNumber`, optional `DefaultTtl`, and `[FromKeyedServices(InstanceKey)] IConnectionMultiplexer`).
3. **DBMS Contracts & DI Lifetimes**:
   - **EF Core (`Postgres`/`SqlServer`/`MySql`)**: `DbContext` base, `UseNpgsql`/`UseSqlServer`/`UseMySql`, `services.AddDbContext<[[DatabaseName]]>()`.
   - **Redis (`StackExchange.Redis`, .NET 8+)**: Register **one** `IConnectionMultiplexer` per physical Redis instance (`[[instance_name]]`) as a **Keyed Singleton**: `services.AddKeyedSingleton<IConnectionMultiplexer>("[[instance_name]]", (_, _) => RedisContextBase.CreateMultiplexer(...))` using `ConfigurationOptions` + `ExponentialRetry`. Multiple logical database contexts (`[[database_name]]`) on the same physical instance (`[[instance_name]]`) **must** share that single `IConnectionMultiplexer` Singleton (preventing socket exhaustion, enabling automatic DI `Dispose()`, eliminating `CA2214` and synchronous constructor I/O, and enabling `IConnectionMultiplexer` mocks in xUnit/NSubstitute), while distinct physical instances get separate keys/multiplexers. Each concrete context (`[[DatabaseName]] : RedisContextBase`) declares `public const string InstanceKey = "[[instance_name]]";`, overrides only `DatabaseNumber` (and `DefaultTtl` if needed), injects `[FromKeyedServices(InstanceKey)] IConnectionMultiplexer multiplexer` passing it to `base(multiplexer)`, exposes `IDatabase Conn`, is registered via `services.AddSingleton<[[DatabaseName]]>()`, and **never** disposes the shared `IConnectionMultiplexer`.
   - **ClickHouse (`ClickHouse.Client`/`ClickHouse.Driver`)**: Dapper-compatible `IDbConnection CreateConnection()`, `services.AddScoped<[[DatabaseName]]>()` (or `AddSingleton` if stateless).
4. **Docs & `.env` Safety**: Add XML `<summary>` on every class and public/overridden member. Never read/edit `.env`, `.env.*`, or `mcp_secrets.env`. Record new env-var keys in `env-example.txt`/`.env-example` with empty/placeholder values only; never hardcode credentials, hosts, or passwords.

## Execution Protocol

1. **Discover & Confirm**: Execute Hard Rule 1 before writing code.
2. **Packages**: Check target `.csproj` for needed drivers (`Npgsql.EntityFrameworkCore.PostgreSQL`, `StackExchange.Redis`, `Microsoft.Extensions.DependencyInjection.Abstractions` for `[FromKeyedServices]` in `.NET 8+` class libraries using Redis, `ClickHouse.Client`/`ClickHouse.Driver`, `DotNetEnv`); add only missing ones.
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
   // Redis (StackExchange.Redis — shared keyed singleton IConnectionMultiplexer per physical instance)
   public abstract class RedisContextBase {
       private readonly IConnectionMultiplexer _multiplexer;
       protected abstract int DatabaseNumber { get; }
       protected virtual int DefaultTtl => DotNetEnv.Env.GetInt("REDIS_DEFAULT_TTL", 3600);
       protected IDatabase Conn => _multiplexer.GetDatabase(DatabaseNumber);

       protected RedisContextBase(IConnectionMultiplexer multiplexer)
           => _multiplexer = multiplexer ?? throw new ArgumentNullException(nameof(multiplexer));

       public static IConnectionMultiplexer CreateMultiplexer(
           string host, int port, string? password = null,
           int? connectTimeout = null, int? syncTimeout = null, int? asyncTimeout = null,
           int? connectRetry = null, int? retryMinMs = null, int? retryMaxMs = null,
           bool? abortOnConnectFail = null) {
           if (string.IsNullOrWhiteSpace(host))
               throw new ArgumentException("[RedisContextBase][CreateMultiplexer] Redis host is null or empty.", nameof(host));
           if (port <= 0)
               throw new ArgumentOutOfRangeException(nameof(port), "[RedisContextBase][CreateMultiplexer] Redis port must be greater than zero.");

           var o = new ConfigurationOptions {
               EndPoints = { { host, port } },
               ConnectTimeout = connectTimeout ?? DotNetEnv.Env.GetInt("REDIS_CONNECT_TIMEOUT", 5000),
               SyncTimeout = syncTimeout ?? DotNetEnv.Env.GetInt("REDIS_SYNC_TIMEOUT", 5000),
               AsyncTimeout = asyncTimeout ?? DotNetEnv.Env.GetInt("REDIS_ASYNC_TIMEOUT", 5000),
               ConnectRetry = connectRetry ?? DotNetEnv.Env.GetInt("REDIS_CONNECT_RETRY", 3),
               ReconnectRetryPolicy = new ExponentialRetry(
                   retryMinMs ?? DotNetEnv.Env.GetInt("REDIS_RETRY_MIN_MS", 1000),
                   retryMaxMs ?? DotNetEnv.Env.GetInt("REDIS_RETRY_MAX_MS", 5000)),
               AbortOnConnectFail = abortOnConnectFail ?? DotNetEnv.Env.GetBool("REDIS_ABORT_ON_CONNECT_FAIL", false)
           };
           if (!string.IsNullOrWhiteSpace(password)) o.Password = password;
           return ConnectionMultiplexer.Connect(o);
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
   // Redis: AuthCache (shares the keyed "Cache" IConnectionMultiplexer; never dispose it here)
   public class AuthCache : RedisContextBase {
       public const string InstanceKey = "Cache";
       protected override int DatabaseNumber => DotNetEnv.Env.GetInt("REDIS_AUTH_DB");
       public AuthCache([FromKeyedServices(InstanceKey)] IConnectionMultiplexer multiplexer) : base(multiplexer) { }
   }
   // ClickHouse
   public class EventsDb : ClickHouseContextBase {
       protected override string ConnectionString => DotNetEnv.Env.GetString("CLICKHOUSE_EVENTS_CONNECTION_STRING");
   }
   ```
   *(Include `using`s, full `namespace`, and XML `<summary>` on generated classes and public/overridden members.)*
5. **DI & Env Sync**: Register concrete contexts in the owning `.csproj`'s `Startup.cs`/`Program.cs` (Rule 3 lifetimes). For Redis, register the keyed `IConnectionMultiplexer` **once per physical `[[instance_name]]`** so all logical DB contexts under that instance share the same Singleton (and DI handles its `Dispose()`):
   ```csharp
   // Register once per physical Redis instance ([[instance_name]] = "Cache")
   services.AddKeyedSingleton<IConnectionMultiplexer>(
       AuthCache.InstanceKey,
       (_, _) => RedisContextBase.CreateMultiplexer(
           DotNetEnv.Env.GetString("REDIS_CACHE_HOST"),
           DotNetEnv.Env.GetInt("REDIS_CACHE_PORT"),
           DotNetEnv.Env.GetString("REDIS_CACHE_PASSWORD")));

   // Register each logical DB context sharing the same "Cache" multiplexer
   services.AddSingleton<AuthCache>();
   ```
   Add all required instance env-var keys (e.g., `REDIS_CACHE_HOST`, `REDIS_CACHE_PORT`, `REDIS_CACHE_PASSWORD`, `REDIS_AUTH_DB`) and optional mother tuning env-var keys (`REDIS_CONNECT_TIMEOUT`, `REDIS_SYNC_TIMEOUT`, `REDIS_ASYNC_TIMEOUT`, `REDIS_CONNECT_RETRY`, `REDIS_RETRY_MIN_MS`, `REDIS_RETRY_MAX_MS`, `REDIS_ABORT_ON_CONNECT_FAIL`, `REDIS_DEFAULT_TTL`) as empty/placeholder values in `env-example.txt`/`.env-example` (never read/edit `.env*`).
6. **Verify & Handoff**: Run `dotnet build`, then follow [dotnet-gen-entity.md](./dotnet-gen-entity.md) for Entities, Views, `DbSet`s, and Models.
