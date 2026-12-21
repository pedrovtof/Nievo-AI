---
name: dotnet-gen-controller
description: "Scaffolding thin .NET Web API controllers (ControllerBase), Request and mandatory Response DTOs ([[Verb]][[Action]]Response), service-owned [[AuthService]] claim extraction, I[[Context]]Service, DI registration, and decoupled NotImplementedException service stubs (no Controller/ControllerBase inheritance)."
---

# .NET Controller Generator (`dotnet-gen-controller`)

## Hard Rules
1. **Project-First Template Discovery & Ask-If-Missing Gate**: Always inspect the project first to identify existing `[[ApiSuccessResponse]]`, `[[PaginatedResponseBase]]<T>`, `[[ApiErrorResponse]]`, the service's own `[[AuthService]]` (and `[[GetClaimMethod]]`), `[[ClaimRequestBase]]`, `[[PaginationRequestBase]]`, `[[PaginationClaimRequestBase]]`, and `[[EnumExtensions]]`. **Whenever any required template type or service does not exist in the project, STOP and ask the user** (name, path, contract, or whether to create it) before generating code.
2. **Mandatory Decoupled `NotImplementedException` Service Stub**: Whenever adding an endpoint linking Controller -> `I[[Context]]Service`, add the signature to `I[[Context]]Service` and create/update `Application/Services/Base/[[Context]]Service.cs` implementing `I[[Context]]Service` only (`public class [[Context]]Service : I[[Context]]Service`) and throwing `new NotImplementedException();`. **Never** inherit `Controller` or `ControllerBase` (nor import/couple to any `Controller`/`BaseController`) in a Service class. Business logic belongs exclusively to [dotnet-gen-service.md](./dotnet-gen-service.md).
3. **Mandatory Dedicated Response Contract**: Every endpoint **must** have `Application/Interfaces/Response/[[Verb]][[Action]]Response.cs` (for data payloads, paginated items inside `[[PaginatedResponseBase]]<[[Verb]][[Action]]Response>`, and status/confirmation `{ Code, Message }` responses alike).
4. **Thin Controllers & Service-Owned Authorization**: Only Web API Controllers inherit `ControllerBase` (or the project's discovered base controller) — never Services. Controllers only route, authorize, extract claims/headers through the service's own `[[AuthService]]` (`_[[authService]].[[GetClaimMethod]](authorization, "[[claim]]")` — each service owns its own authorization service), and delegate to `_[[context]]Service.[[MethodName]](request)` — zero validation or business logic.
5. **Zero `.env` Reads**: Never read `.env*` or `mcp_secrets.env` (inspect only `.env-example` / `env-example.txt`); never hardcode credentials.

---

## Execution Protocol

1. **Collect Inputs & Inspect**: Require endpoint name and context; inspect `.slnx`/`.sln`, Web API projects, `Startup.cs`/`Program.cs`, controllers, `Application/Interfaces/{Request,Response,Services}`, `Application/Services/Base/`, and existing `[[AuthService]]`, response envelopes, and request base classes. **If any referenced template type (`[[AuthService]]`, `[[ApiSuccessResponse]]`, `[[PaginatedResponseBase]]<T>`, `[[ApiErrorResponse]]`, `[[ClaimRequestBase]]`, `[[PaginationRequestBase]]`, `[[PaginationClaimRequestBase]]`, `[[EnumExtensions]]`) does not exist in the project, stop and ask the user** before generating code. Clarify any missing detail: target API project, scope (`Public`/`Private`/`Admin`) + version (`v1` default), HTTP verb & route, `[Authorize]`/`[AllowAnonymous]` & headers, and Request/Response shape.
2. **Packages/References**: Verify `Application`, authentication packages (e.g., `Microsoft.AspNetCore.Authentication.JwtBearer` or the project's configured auth package), and `Swashbuckle.AspNetCore` in `.csproj`; add only strictly required references.
3. **Create Contracts** (XML `<summary>` + `[JsonPropertyName("snake_case")]`, `[FromQuery(Name = "snake_case")]`):
   - **Request**: `Application/Interfaces/Request/[[Verb]][[Action]]Request.cs` (inherit the project's `[[ClaimRequestBase]]` / `[[PaginationRequestBase]]` / `[[PaginationClaimRequestBase]]` as needed).
   - **Response**: `Application/Interfaces/Response/[[Verb]][[Action]]Response.cs` (wrapped in `[[ApiSuccessResponse]]` or `[[PaginatedResponseBase]]<[[Verb]][[Action]]Response>` / `[[ApiErrorResponse]]` in `[ProducesResponseType]`):
     - Data/paginated: parameterless constructor + `public [[Verb]][[Action]]Response([[Domain]]View view)` mapping properties.
     - Status/confirmation: `[JsonPropertyName("code")] public int Code { get; set; }`, `[JsonPropertyName("message")] public string Message { get; set; }`, parameterless constructor + `public [[Verb]][[Action]]Response(System.Enum enumValue) { Code = Convert.ToInt32(enumValue); Message = enumValue.GetDescription(); }` (via `[[EnumExtensions]]`).
4. **Service Interface & Stub**:
   - Create/update `Application/Interfaces/Services/I[[Context]]Service.cs` (or `IPublic[[Context]]Service` / `IPrivate[[Context]]Service`) with `Task<IActionResult> [[MethodName]]([[Verb]][[Action]]Request request);`.
   - Create/update `Application/Services/Base/[[Context]]Service.cs` (`public class [[Context]]Service : I[[Context]]Service`) throwing `new NotImplementedException();`. **Never** inherit `Controller` or `ControllerBase` (nor import/couple to `Controller`/`BaseController`) in a Service class.
5. **Controller** (`[[ApiProject]]/Controllers/[[Scope]]/v1/[[Context]]Controller.cs` — inherits `ControllerBase`, or the project's discovered base controller when one exists):
   ```csharp
   namespace [[ApiProject]].Controllers.[[Scope]];

   [ApiController]
   [Route("api/[[scope_lower]]/v1/[controller]")]
   public class [[Context]]Controller : ControllerBase
   {
       private readonly I[[Context]]Service _[[context]]Service;
       private readonly [[AuthService]] _[[authService]]; // Service-owned authorization service (interface or concrete type)

       public [[Context]]Controller(I[[Context]]Service [[context]]Service, [[AuthService]] [[authService]])
       {
           _[[context]]Service = [[context]]Service;
           _[[authService]] = [[authService]];
       }

       [HttpPost("[[subroute]]")]
       [Authorize]
       [ProducesResponseType(typeof([[ApiSuccessResponse]]), StatusCodes.Status201Created)]
       [ProducesResponseType(typeof([[ApiErrorResponse]]), StatusCodes.Status400BadRequest)]
       public async Task<IActionResult> [[MethodName]]([FromHeader] string authorization, [FromBody] [[Verb]][[Action]]Request request)
       {
           request.[[SetClaimMethod]](await _[[authService]].[[GetClaimMethod]](authorization, "[[claim]]"));
           return await _[[context]]Service.[[MethodName]](request);
       }
   }
   ```
6. **DI & Build**: Register `services.AddScoped<I[[Context]]Service, [[Context]]Service>();` (and the service's `[[AuthService]]` if not already registered) in `Startup.cs` (`ConfigureServices`) or `Program.cs`, then run `dotnet build`.
7. **Next Steps**: Implement logic in [dotnet-gen-service.md](./dotnet-gen-service.md), then tests in [dotnet-gen-test.md](./dotnet-gen-test.md), and the sequence diagram in [sequence-diagram.md](../../documentation/mermaid/sequence-diagram.md).
