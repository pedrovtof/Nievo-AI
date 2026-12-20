---
name: dotnet-gen-test
description: xUnit controller and service tests using native xUnit Assert.* only (no third-party assertion libraries), covering 100% of handled returns, requiring a ready controller/service (no NotImplementedException), and enforcing ITestOutputHelper payload logging.
---

# .NET Test Generator (`dotnet-gen-test`)

## Hard Rules
1. **Controller & Readiness Pre-Flight Gate**: Always require the **Controller name** and verify the Controller, target endpoint, and concrete Service method exist and **do not** throw `NotImplementedException`. If missing or unimplemented, **STOP** and instruct the user to finish [dotnet-gen-controller.md](./dotnet-gen-controller.md) / [dotnet-gen-service.md](./dotnet-gen-service.md) first.
2. **Project-First Template Discovery & Ask-If-Missing Gate**: Always inspect the project and test suite first to identify existing `[[ServiceTestBase]]`, `[[DbContextTestFactory]]`, service-owned `[[AuthService]]`, `[[ApiErrorsEnum]]`, `[[ApiErrorResponse]]`, `[[EnumExtensions]]`, and Bogus `[[locale]]` conventions. **Whenever any required test base, factory, authorization service, or contract type does not exist, STOP and ask the user** (name, path, or whether to scaffold it) before generating tests.
3. **Native xUnit Assertions Only**: Use **only native xUnit `Assert.*`** methods (`Assert.Same`, `Assert.Equal`, `Assert.NotNull`, `Assert.Contains`, `Assert.IsType`, etc.) alongside `NSubstitute` for mocks and `Bogus` for test data. Do **not** add or use third-party fluent assertion libraries.
4. **100% Handled Return Coverage (Keep Tests Simple)**: Write 1 simple, direct `[Fact]` per built-in FluentValidation rule (`400`) — avoiding over-engineered helpers or redundant permutations — 1 `[Fact]` per `[[ApiErrorsEnum]]` business error branch (`400`/`401`/`403`/`404`/`409`/etc.), and 1 `[Fact]` per success branch (empty list, populated data, filters, DB mutations).
5. **Mandatory `ITestOutputHelper` Logging**: Every `[Fact]` **must** print serialized response content (Enum `code` + `message` or data payload) and `[PASS]`/`[FAIL]` status via `ITestOutputHelper`.
6. **Zero `.env` Reads**: Never read `.env*` or `mcp_secrets.env`; never put real credentials in fixtures.

---

## Execution Protocol

1. **Pre-Flight Check & Template Discovery**: Ask for the Controller name if omitted; locate `[[ApiProject]]/Controllers/.../[[ControllerName]].cs`, `I[[Context]]Service.cs`, `[[Context]]Service.cs`, Validators, `[[AuthService]]`, `[[ApiErrorsEnum]]`, `[[ApiErrorResponse]]`, `[[ServiceTestBase]]`, and `[[DbContextTestFactory]]`. Enforce a hard stop if any stub throws `NotImplementedException`, and **stop to ask the user** whenever any required test base, factory, authorization service, or contract type does not exist.
2. **Enumerate Coverage Matrix**: List every FluentValidation branch, `[[ApiErrorsEnum]]` return path, and success branch.
3. **Test Infrastructure**:
   - **Request Builders** (`[[TestsProject]]/Build/Request/[[Verb]][[Action]]RequestBuilder.cs`): inherit the Request DTO, populate defaults with `Bogus.Faker("[[locale]]")` (matching the test project's locale or confirming with the user), and expose `.With[[Prop]](...)` and `.WithInvalid[[Prop]](...)`.
   - **Entity Fakers** (`[[TestsProject]]/Mocks/Fakers/[[Entity]]Faker.cs`): static `Bogus.Faker<TEntity>`.
   - **In-Memory SQLite**: reuse the project's `[[ServiceTestBase]]` and `[[DbContextTestFactory]]` (`ATTACH DATABASE ':memory:' AS [[schema]]`), or ask the user how to name/scaffold them if absent. For new tables, add `CREATE TABLE IF NOT EXISTS [[schema]].[[table]] (...)` and `INSERT OR REPLACE INTO [[schema]].[[table]] SELECT * FROM main.[[table]];` sync so Dapper `JOIN`s see EF Core inserts.
4. **Controller Unit Tests** (`[[TestsProject]]/API/[[Service]]/[[Scope]]/[[Context]]Controller[[Scope]]Test.cs`):
   Mock `I[[Context]]Service` and the service's own `[[AuthService]]` with `NSubstitute` (e.g., `Substitute.For<I[[AuthService]]>()` or a test stub/mock for `[[AuthService]]`), assert with native xUnit `Assert.*` (`Assert.Same(expected, result)`, `await _mockService.Received(1).[[MethodName]](request)`), and log via `_output.WriteLine(...)`.
5. **Service/Endpoint Tests** (`[[TestsProject]]/API/[[Service]]/[[Scope]]/[[EndpointMethod]]Test.cs`):
   Group into `#region BadRequest Errors`, `#region NotFound Errors` (plus other HTTP status codes), and `#region Success`. Include `LogTestResult`:
   ```csharp
   protected void LogTestResult(string scenario, IActionResult result, bool passed)
   {
       var obj = result as ObjectResult;
       var status = obj?.StatusCode ?? (result as StatusCodeResult)?.StatusCode;
       var json = JsonSerializer.Serialize(obj?.Value, new JsonSerializerOptions { WriteIndented = true });
       Output.WriteLine($"[{(passed ? "PASS" : "FAIL")}] {scenario} | StatusCode={status}\nContent: {json}");
   }
   ```
   Assert with native xUnit `Assert.*` (`Assert.IsType`, `Assert.Equal`, `Assert.Contains`) that `[[ApiErrorResponse]]` contains the expected `(int)[[ApiErrorsEnum]].[[ENUM]]` and `.GetDescription()`, then call `LogTestResult(nameof([[TestMethod]]), result, passed: true);`.
6. **Execute & Verify**:
   ```bash
   dotnet test --filter "FullyQualifiedName~[[TestClassName]]" --logger "console;verbosity=detailed"
   dotnet test
   ```
   Confirm zero failures, zero skips, and visible printed payloads + `[PASS]` for every test.
