---
name: dotnet-gen-service
description: "Performant, decoupled .NET Service implementation (no Controller/ControllerBase inheritance; concrete ObjectResult returns) with simple, flat built-in FluentValidation request validators, [[ApiErrorsEnum]] numeric ID + message returns, strict [[Verb]][[Action]]Response adherence, and Cache-Aside/Model orchestration."
---

# .NET Service Implementation (`dotnet-gen-service`)

## Hard Rules
1. **Project-First Template Discovery & Ask-If-Missing Gate**: Always inspect the project first to identify existing `[[ApiSuccessResponse]]`, `[[PaginatedResponseBase]]<T>`, `[[ApiErrorResponse]]`, `[[ApiErrorItem]]`, `[[ApiErrorsEnum]]` (`[[ApiErrorsEnumPath]]`), `[[EnumExtensions]]`, and `[[WriteDbContext]]` / `[[ReadDbContext]]` (or single `[[DbContext]]`). **Whenever any required type, enum, or file does not exist in the project, STOP and ask the user** (name, path, contract, or whether to create it) before generating code.
2. **Structured Enum ID + Message (`[[ApiErrorItem]]`)**: Every handled error or status return **must** expose `{ code: (int)enumValue, message: enumValue.GetDescription() }` using the project's `[[ApiErrorItem]]` DTO.
3. **Strict `[[Verb]][[Action]]Response` Contract Adherence**: Always return `[[Verb]][[Action]]Response` inside `[[ApiSuccessResponse]]` (or `[[PaginatedResponseBase]]<[[Verb]][[Action]]Response>`). Never return anonymous objects (`new { ... }`), raw Entities, or unwrapped primitives.
4. **Enum-Driven Business Rules**: Map every validation, error, and status scenario in `[[ApiErrorsEnum]]` at `[[ApiErrorsEnumPath]]` (`#region [[MethodName]]`, `[[ENDPOINT]]_[[SERVICE]]_[[HTTP_STATUS]]_[[ERROR_NAME]]`, XML `<summary>`, `[Description("...")]`). Never renumber existing enum values.
5. **Performance & Layering**: `[[Context]]Service` implements `I[[Context]]Service` directly and **never** inherits `Controller` or `ControllerBase` (nor imports/references Controller classes); return concrete `IActionResult` / `ObjectResult` types (`new OkObjectResult(...)`, `new BadRequestObjectResult(...)`, `new ObjectResult(...) { StatusCode = ... }`) instead of `ControllerBase` helper methods (`Ok(...)`, `BadRequest(...)`, `StatusCode(...)`). Fail fast with FluentValidation before I/O; keep all data access inside Models (`[[ReadDbContext]]` for reads, `[[WriteDbContext]]` for writes, or the confirmed single `[[DbContext]]`; never direct `DbContext`/SQL in Services), restricting EF Core ORM to simple single-table `&&`-only operations (including simple `IN`) and delegating `JOIN`s, `COUNT(*) OVER()`, and complex `SELECT`/`UPDATE`/`DELETE` with `AND`/`OR` predicates to parameterized Dapper SQL (via [dotnet-gen-entity.md](./dotnet-gen-entity.md)); use Redis Cache-Aside for hot reference data; avoid N+1 queries; short-circuit empty paginated sets; use `await` end-to-end (never `.Result`, `.Wait()`, or `Task.Run`).
6. **Simple, Flat FluentValidation Request Validators**: Keep `Interfaces/Validator/[[Verb]][[Action]]ValidatorAsync.cs` flat and easy to read and edit. Chain only simple built-in FluentValidation rules directly on `RuleFor(x => x.[[PropOrGetter]])` (`.NotEmpty()`, `.NotNull()`, `.EmailAddress()`, `.MinimumLength()`, `.MaximumLength()`, `.Length()`, `.GreaterThan()`, `.GreaterThanOrEqualTo()`, `.LessThan()`, `.LessThanOrEqualTo()`, `.InclusiveBetween()`, `.ExclusiveBetween()`, `.Matches()`, `.IsInEnum()`), each bound with `.WithErrorCode(((int)[[ApiErrorsEnum]].[[ENUM]]).ToString())` and `.WithMessage([[ApiErrorsEnum]].[[ENUM]].GetDescription())`. **Forbidden** in validators: nested `When(..., () => { ... })` blocks, whole-object `RuleFor(x => x)` with helper predicates (e.g., `.Must(HasAtLeastOneUpdatableField)`), and custom `.Must(x => ...)` lambdas reimplementing basic checks (e.g., `!string.IsNullOrWhiteSpace(x)`, `x!.Trim().Length > 1 && x.Trim().Length < 100`, `x!.Length <= 255`). Built-in format and length validators already skip `null` by default (and `.NotEmpty()` already rejects `null`, `""`, and whitespace); cross-field or business-state checks (e.g., "at least one updatable field" in `PATCH`) belong in the **Service**, not the Validator.
7. **Zero `.env` Reads**: Never read `.env*` or `mcp_secrets.env`; never hardcode secrets.

---

## Execution Protocol

1. **Inspect Components & Rules**: Read `I[[Context]]Service.cs`, `[[Context]]Service.cs`, `Response/[[Verb]][[Action]]Response.cs` (create via [dotnet-gen-controller.md](./dotnet-gen-controller.md) if missing), `Request/[[Verb]][[Action]]Request.cs`, `[[ApiErrorsEnumPath]]` (`[[ApiErrorsEnum]]`), `[[EnumExtensions]]`, response envelope types (`[[ApiSuccessResponse]]`, `[[PaginatedResponseBase]]<T>`, `[[ApiErrorResponse]]`, `[[ApiErrorItem]]`), Models, Cache services, and `Startup.cs`/`Program.cs`. **If any template type or enum file is missing, stop and ask the user** before generating code, and clarify ambiguous business rules or HTTP status codes first.
2. **Define `[[ApiErrorsEnum]]` Members**: Add XML `<summary>` + `[Description("...")]` under `#region [[MethodName]]`.
3. **Complement Lower Layers & Sibling Skills**:
   - Missing Entity/View/`DbSet`/Model query -> invoke [dotnet-gen-entity.md](./dotnet-gen-entity.md).
   - **Validator** (`Interfaces/Validator/[[Verb]][[Action]]ValidatorAsync.cs`): keep rules flat using built-in FluentValidation checks bound to `(int)[[ApiErrorsEnum]]` via `.WithErrorCode(...).WithMessage(...)`, and map failures to `List<[[ApiErrorItem]]>` inside `[[ApiErrorResponse]]`:
     ```csharp
     RuleFor(x => x.[[PropOrGetter]])
         .NotEmpty()
             .WithErrorCode(((int)[[ApiErrorsEnum]].[[ENUM_EMPTY]]).ToString())
             .WithMessage([[ApiErrorsEnum]].[[ENUM_EMPTY]].GetDescription())
         .EmailAddress()
             .WithErrorCode(((int)[[ApiErrorsEnum]].[[ENUM_INVALID]]).ToString())
             .WithMessage([[ApiErrorsEnum]].[[ENUM_INVALID]].GetDescription());

     // AVOID: When(..., () => { RuleFor(...); }), RuleFor(x => x).Must(HasAtLeastOneUpdatableField),
     // or custom .Must(x => !string.IsNullOrWhiteSpace(x) / x!.Length <= 255). Put cross-field checks in the Service.

     if (!validatorResult.IsValid)
     {
         var errors = validatorResult.Errors
             .Select(e => new [[ApiErrorItem]](int.TryParse(e.ErrorCode, out var c) ? c : 0, e.ErrorMessage)).ToList();
         return new BadRequestObjectResult(new [[ApiErrorResponse]](errors));
     }
     ```
     *(Confirm with the user if migrating a legacy `[[ApiErrorResponse]]` that accepts `List<string>`.)*
   - **Cache-Aside & Helpers**: Extract private helpers (`Get[[Entity]]WithCacheAsync`) or `Application/Helper/` utilities; register new Models and Helpers in `Startup.cs` / `Program.cs`.
4. **Implement Return Contracts** (concrete `ObjectResult` types — never `ControllerBase` helper methods):
   - Status/confirmation: `return new ObjectResult(new [[ApiSuccessResponse]](new [[Verb]][[Action]]Response([[ApiErrorsEnum]].[[SUCCESS]]))) { StatusCode = StatusCodes.Status201Created };`
   - Single item: `return new OkObjectResult(new [[ApiSuccessResponse]](new [[Verb]][[Action]]Response(view)));`
   - Paginated (short-circuit when empty): `return new OkObjectResult(new [[ApiSuccessResponse]](new [[PaginatedResponseBase]]<[[Verb]][[Action]]Response>(request.Page, request.PageSize, records, items.Select(x => new [[Verb]][[Action]]Response(x)).ToList())));`
   - Error status (e.g., 400 / 404 / 409): `return new BadRequestObjectResult(new [[ApiErrorResponse]](errors));` or `return new ObjectResult(new [[ApiErrorResponse]](errors)) { StatusCode = StatusCodes.Status404NotFound };`
5. **Build & Test Handoff**: Run `dotnet build`, then proceed to [dotnet-gen-test.md](./dotnet-gen-test.md).
