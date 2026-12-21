---
name: dotnet-gen-startup
description: "Standardized .NET Web API Program.cs/Startup.cs generator: DotNetEnv, FluentValidation CascadeMode.Stop, CORS, ModelState/JWT/GlobalException pipeline, Swagger + XML docs + Bearer auth, and single-lifetime DI."
---

# .NET Web API Startup Generator (`dotnet-gen-startup`)

## Hard Rules
1. **Discover & Confirm**: Inspect `.slnx`/`.sln`, target API `.csproj` (`[[ApiProject]]` / `[[PROJECT_NAME]].[[ApiModule]]`), `[[PROJECT_NAME]].Application`, existing `Program.cs`/`Startup.cs`, `[[ApiResponsePipelineExtensions]]`, `[[GlobalExceptionMiddleware]]`, `[[AuthConfig]]`, `[[AuthService]]`, DB contexts, and `env-example.txt`/`.env-example`. Before generating/overwriting, confirm: target `.csproj`, Swagger `[[ApiTitle]]`/`[[ApiVersion]]`, CORS (permissive default vs. restricted origins), auth mode (JWT Bearer via `[[AuthConfig]]` vs. none/custom), and missing template types — **stop and ask** if required types do not exist.
2. **Separation of Concerns**: `Program.cs` runs bootstrap only; `Startup.cs` sets `Configuration` and `ValidatorOptions.Global.DefaultRuleLevelCascadeMode = CascadeMode.Stop;` in its constructor and splits setup into `ConfigureServices`, `Configure`, and `ConfigureSwagger`.
3. **Pipeline Order & Single DI Lifetime**: Register `app.[[UseGlobalExceptionMiddleware]]();` **first** in `Configure`, immediately before `app.UseCors()` and `app.UseAuthentication()`/`app.UseAuthorization()`, so `[[GlobalExceptionMiddleware]]` captures authentication, authorization, CORS, and controller exceptions without letting them escape unhandled (never move it after CORS or Auth; omit `UseAuthentication()` only if auth mode is none). Enforce the exact `Configure` order below, and never register a service under conflicting lifetimes (e.g., never `AddSingleton` and `AddScoped` for cache).
4. **Docs, Logs & `.env` Safety**: Add XML `<summary>` on `Startup`, constructor, `Configuration`, and public methods; use US English `Console.WriteLine` logs (`Configured`, `Built`, `Initialized`). Never read/edit `.env`, `.env.*`, or `mcp_secrets.env`; add new env keys as empty/placeholder values in `env-example.txt`/`.env-example`.

## Execution Protocol
1. **Discover & Confirm** (Hard Rule 1).
2. **Packages & XML Docs**: Ensure `.csproj` has `DotNetEnv`, `FluentValidation`, `Swashbuckle.AspNetCore`, `Microsoft.AspNetCore.Authentication.JwtBearer` (if JWT), and `<GenerateDocumentationFile>true</GenerateDocumentationFile>`. Add only missing entries.
3. **`Program.cs`** (`[[ApiProject]]/Program.cs`):
   ```csharp
   using [[ApiProject]];
   var builder = WebApplication.CreateBuilder(args);
   DotNetEnv.Env.TraversePath().Load();
   var startup = new Startup(builder.Configuration);
   startup.ConfigureServices(builder.Services);
   var app = builder.Build();
   if (app.Environment.IsDevelopment()) { app.UseSwagger(); app.UseSwaggerUI(); Console.WriteLine("Initialized Swagger"); }
   Console.WriteLine($"Built and starting {builder.Environment.ApplicationName} ({builder.Environment.EnvironmentName})");
   startup.Configure(app, builder.Environment);
   ```
4. **`Startup.cs`** (`[[ApiProject]]/Startup.cs`) — add discovered `using`s, XML `<summary>`s, and US English `Console.WriteLine` logs; omit unused auth/CORS/Swagger blocks only when confirmed:
   - **Constructor**: `Configuration = configuration; ValidatorOptions.Global.DefaultRuleLevelCascadeMode = CascadeMode.Stop;` (property `public IConfiguration Configuration { get; }`).
   - **`ConfigureServices(IServiceCollection services)`**:
     - CORS: `services.AddCors(o => o.AddDefaultPolicy(p => p.AllowAnyOrigin().AllowAnyHeader().AllowAnyMethod()))` (or `WithOrigins(...)` when restricted).
     - Controllers: `services.AddControllers().ConfigureApiBehaviorOptions(o => o.InvalidModelStateResponseFactory = [[ApiResponsePipelineExtensions]].[[BuildInvalidModelStateResult]]);` + `services.AddEndpointsApiExplorer();` + `ConfigureSwagger(services);`.
     - JWT (`JwtBearerDefaults.AuthenticationScheme`): key `Encoding.ASCII.GetBytes([[AuthConfig]].PrivateKey)`, `SaveToken = true`, `RequireHttpsMetadata = false` (`true` in HTTPS-enforced envs), `TokenValidationParameters` (`ValidateIssuer`, `ValidateAudience`, `ValidateIssuerSigningKey`, `ValidateLifetime` = `true`; `IssuerSigningKey = new SymmetricSecurityKey(key)`; `ValidIssuer = [[AuthConfig]].Issuer`; `ValidAudience = [[AuthConfig]].Audience`; `ClockSkew = TimeSpan.FromMinutes(5)`), `Events = [[ApiResponsePipelineExtensions]].[[CreateStandardizedJwtBearerEvents]]()`, then `services.AddAuthorization();`.
     - DI groups:
       - Databases: `AddDbContext<[[WriteDbContext]]>()`, `AddDbContext<[[ReadDbContext]]>()` (Redis/ClickHouse per [dotnet-gen-context.md](./dotnet-gen-context.md): keyed singleton `IConnectionMultiplexer` for Redis).
       - Cache: `AddSingleton<[[CacheService]]>()`.
       - Transient: `AddTransient<[[AuthConfig]]>()`.
       - Scoped: `// Others` (`[[AuthService]]`, `[[InfraProvider]]`), `// Models` (`[[Domain]]Model`), `// Services` (`I[[Context]]Service, [[Context]]Service`).
   - **`Configure(WebApplication app, IWebHostEnvironment env)`**: exact order:
     ```csharp
     app.[[UseGlobalExceptionMiddleware]](); // Must precede UseCors/UseAuthentication/UseAuthorization to capture auth/authz errors
     app.UseCors();
     app.UseAuthentication(); // Omit only when auth mode is none
     app.UseAuthorization();
     app.MapControllers();
     app.Run();
     ```
   - **`ConfigureSwagger(IServiceCollection services)`**: `AddSwaggerGen`:
     - `SwaggerDoc("[[ApiVersion]]", new OpenApiInfo { Title = "[[ApiTitle]]", Version = "[[ApiVersion]]" })`
     - `IncludeXmlComments(Path.Combine(AppContext.BaseDirectory, $"{Assembly.GetExecutingAssembly().GetName().Name}.xml"))`
     - `AddSecurityDefinition("Bearer", new OpenApiSecurityScheme { Name = "Authorization", Type = SecuritySchemeType.Http, Scheme = "bearer", BearerFormat = "JWT", In = ParameterLocation.Header, Description = "Enter the JWT token in the format: Bearer {token}" })`
     - `AddSecurityRequirement` (use `OpenApiSecuritySchemeReference("Bearer", doc)` on `Microsoft.OpenApi` v2+ / Swashbuckle v10+; `OpenApiReference` on older Swashbuckle versions).
5. **Env Sync, Build & Next Steps**: Record new `[[AuthConfig]]`/DB env keys in `env-example.txt`/`.env-example` (never `.env*`), run `dotnet build`, then follow [dotnet-gen-context.md](./dotnet-gen-context.md) and [dotnet-gen-controller.md](./dotnet-gen-controller.md).
