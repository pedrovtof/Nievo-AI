---
name: postman
description: "Autonomous, creation-only Postman MCP workflow for syncing HTTP endpoints into a workspace, LOCAL environment only, true nested single-segment folders ([[module]] -> [[route]] -> [[action_name]]), cURL-documented success + /testes/ (error_*, stress_*), and verified non-empty URLs."
---

# Postman Endpoint Synchronization (`postman`)

## Hard Rules
1. **Creation-Only, Zero Execution**: Only create/update Postman artifacts. **Never** run `curl`, `wget`, `httpie`, `fetch`, `Invoke-RestMethod`, Postman Runner, Newman, MCP `run*` tools, or start local servers.
2. **Fully Autonomous (Zero Confirmation Gates)**: Never pause or ask the user for review/approval before creating workspaces, `LOCAL` env vars, folders, `success`, or `/testes/` (`error_*`, `stress_*`) requests. Prefer a single atomic `createCollection` / `putCollection` upsert.
3. **Strict `LOCAL`-Only Environment**: Only call `getEnvironment` / `putEnvironment` / `updateEnvironment` on the environment named **`LOCAL`**. **Never** read, copy from, or modify `DEV`, `QA`, `HML`, `HOMOLOG`, `STAGING`, `PROD`, or any non-`LOCAL` environment.
4. **Zero `.env` Reads**: Never read `.env*` or `mcp_secrets.env`. Discover localhost ports only from safe files (`launchSettings.json`, `appsettings.Development.json`, `Program.cs`/`Startup.cs`, `docker-compose.yml`, `Makefile`, `package.json`, `pyproject.toml`, `application.yml`, `.env-example`/`env-example.txt`) or stack defaults (`.NET: 5000`, `Python: 8000`, `Node/TS: 3000`, `Java/Go: 8080`).
5. **True Nested Single-Segment Folders (Zero `/`, Zero HTTP-Verb Folders)**: Split routes into nested `{ "name": "[[segment]]", "item": [...] }` objects: `[[module]] -> [[route segments]] -> [[action_name]]` (`snake_case`, e.g. `create_user_bank`, `delete_user_bank`). Sibling HTTP methods on the same path share the same resource folder under distinct `[[action_name]]` subfolders. Never include `/` in a folder `name` and never create `GET`/`POST`/`PUT`/`PATCH`/`DELETE` folders.
6. **Case-Insensitive Folder Deduplication**: Before creating any folder (or `testes` / `test` subfolder), match existing sibling names via `name.replace(/\/+$/, "").toLowerCase()` and reuse them.
7. **Mandatory Non-Empty URL on 100% of Requests**: Every `success`, `error_*`, and `stress_*` request **must** declare an explicit non-empty URL matching the active MCP tool schema (never omitted, never `""`/`{}`/`null`, never inherited from `success`, never `cURL`-only in `description`), verified via pre-upsert check and read-only post-upsert audit (`getCollection` / `getCollectionRequest`).
8. **Preserve Unrelated Assets & No Git Commits**: Preserve all unrelated existing items and their `request.url` verbatim on merge. Leave `changelog.md`, commits, and pushes to `git-admin`.

---

## MCP Integration & Channels
Uses the `postman` server inside `nievo_ai` Docker MCP Gateway (`postman.postman-api-key` in `mcp_secrets.env`). Tool names may be prefixed by client/plugin (e.g., `nievo_nievo_ai`); match exact registered tool names.

| Capability | Primary Postman MCP Tool(s) | Usage |
| :--- | :--- | :--- |
| Workspaces | `getWorkspaces`, `createWorkspace` | Match `[[ProjectName]]` case-insensitively; create if missing. |
| `LOCAL` Env | `getEnvironments`, `getEnvironment`, `createEnvironment`, `putEnvironment`/`updateEnvironment` | Filter `getEnvironments` strictly for `name == "LOCAL"`. Non-destructively append missing reusable vars without overwriting developer values. |
| Read-Only Inspect | `getCollections`, `getCollection`, `getCollectionRequest` | Inspect tree before merge and run post-upsert URL audit. |
| Atomic Upsert (Preferred) | `createCollection`, `putCollection` | Merge nested Collection v2.1.0 `item[]` tree and upsert in one call. |
| Granular Fallback | `createCollectionFolder`, `createCollectionRequest`, `updateCollectionRequest` | Use only if `putCollection` is unavailable/rejects nesting or `getCollection` is truncated. Create **one segment per call** and use the **flat** request payload schema. |
| Offline Fallback | *(MCP unavailable/unauth)* | Notify user (pointing to [setup.md](../../setup/setup.md) without reading secrets) and output Collection v2.1.0 JSON + `LOCAL` env JSON + `cURL` commands. |

---

## Hierarchy & `LOCAL` Variables

### Module & Collection Resolution (Language-Agnostic)
Strip project prefixes and structural dirs (`src`, `apps`, `services`, `packages`, `Code`, `modules`):
- `.NET` `Nievo.Portal.Core` -> `core`; `Nievo.Portal.Auth.Api` -> `auth`
- `Python` `services/core` / `apps/billing` -> `core` / `billing`
- `Node/TS` `apps/core` / `packages/payments` -> `core` / `payments`
- `Java/Go` `com.nievo.portal.core` / `cmd/core` -> `core`
- **Layout**: Use collection `[[ProjectName]]` with `[[module]]` as root folder (or reuse an existing `[[module]]` collection case-insensitively starting directly at route segments).

### `LOCAL` Reusable Variables Only (Never Over-Parametrize)
- Create/use in `LOCAL`: `host_[[module]]` (`http://localhost`), `host_port_[[module]]` (or reuse existing `host_port`), `bearer_token_[[module]]` (secret, `[[SEU_TOKEN_JWT]]`), `api_key_[[module]]`/`tenant_id_[[module]]` (only if shared across endpoints), `default_page` (`1`), `default_page_size` (`10`), `default_active`/`default_sort_order` (if project-standard).
- **Keep endpoint-specific fields literal** in request payloads/params (never add `name`, `email`, `cpf`, error triggers, or stress payloads to `LOCAL`).

---

## Request Specifications & URL Schemas

### 1. Happy-Path (`success`)
- Inside `[[action_name]]`, create request `success` with `{{host_[[module]]}}:{{host_port_[[module]]}}`, `{{bearer_token_[[module]]}}` (if protected), valid literal body/params, and `description` containing:
  - Endpoint, required `LOCAL` vars, expected HTTP status & Response contract.
  - Copy-pasteable **`cURL`** expanding `http://localhost:[[port]]` with `[[SEU_TOKEN_JWT]]` placeholder.
  - **Non-Idempotency Note** (when unique constraints or fixed-ID deletes fail on repeat): state first-run guarantee and which field to rotate (`email`, `{{$timestamp}}`, or cleanup).

### 2. Errors (`/testes/error_[[enum_name]]_[[expected_status]]`)
- Cover **100%** of handled errors (FluentValidation, auth middleware `error_unauthorized_401` / `error_forbidden_403`, domain/service guards, DB conflicts).
- **Enum Normalization**: From a `.NET` `[[ApiErrorsEnum]]` (`[[ENDPOINT]]_[[SERVICE]]_[[STATUS]]_[[ERROR_NAME]]`), strip prefix -> `error_[[error_name_snake_case]]_[[status]]` (e.g., `error_user_already_exists_400`), and record full Enum symbol, numeric code, `[Description]`, precondition, and `cURL` in `description`. Adapt other language enums directly to `snake_case`.
- Omit `Authorization` or send literal invalid token for `401`/`403` tests; keep `{{host_[[module]]}}:{{host_port_[[module]]}}` and literal trigger inputs. Optional static `pm.test(...)` metadata allowed (never executed).

### 3. Stress (`/testes/stress_[[scenario]]_[[expected_status]]`)
Add only contextual scenarios fitting the endpoint (`stress_oversized_payload_400`/`413`, `stress_max_length_fields_400`, `stress_concurrent_duplicate_400`/`409`, `stress_excessive_page_size_400`, `stress_high_frequency_search_200`, `stress_rate_limit_exceeded_429`). Include rationale, suggested Postman Runner settings (`Iterations`, `Delay`), and `cURL` in `description`.

### 4. Exact URL Payload Schemas (Zero Blank URLs)

| Field | Collection v2.1.0 (`createCollection` / `putCollection`) | Flat Collection Requests API (`createCollectionRequest` / `updateCollectionRequest`) |
| :--- | :--- | :--- |
| **URL** | `item.request.url` object: **mandatory** non-empty `raw`, `host` (`["{{host_core}}"]`), `port` (`"{{host_port_core}}"`), `path` (segments, `:id` for path params), plus `query` (`[{key, value}]`) / `variable` (`[{key, value}]`) when used | Top-level **`url`** (**mandatory non-empty string** matching active tool schema) |
| **Method / Folder** | `item.request.method` inside nested `item[]` | Top-level `method`, `folder` (or `folderId` per tool schema) |
| **Headers / Query / Path** | `item.request.header`, `url.query`, `url.variable` | Top-level `headerData` (or `headers`), `queryParams`, `pathVariableData` |
| **Body / Desc** | `item.request.body` (`mode: "raw"`, `raw`, `options.raw.language: "json"`), `item.request.description` | Top-level `dataMode: "raw"`, `rawModeData`, `dataOptions`, `description` |

**Collection v2.1.0 Skeleton (Nested Tree + `request.url`)**:
```json
{
  "name": "core",
  "item": [{
    "name": "api",
    "item": [{
      "name": "v1",
      "item": [{
        "name": "banks",
        "item": [{
          "name": "delete_user_bank",
          "item": [
            {
              "name": "success",
              "request": {
                "method": "DELETE",
                "header": [
                  { "key": "Accept", "value": "application/json" },
                  { "key": "Authorization", "value": "Bearer {{bearer_token_core}}" }
                ],
                "url": {
                  "raw": "{{host_core}}:{{host_port_core}}/api/v1/banks/:id",
                  "host": ["{{host_core}}"],
                  "port": "{{host_port_core}}",
                  "path": ["api", "v1", "banks", ":id"],
                  "variable": [{ "key": "id", "value": "1" }]
                },
                "description": "**Endpoint**: `DELETE /api/v1/banks/{id}`\n**Expected**: `200 OK`\n> Non-idempotent: succeeds on first run while id `1` is active.\n### cURL\n```bash\ncurl --location --request DELETE 'http://localhost:5000/api/v1/banks/1' --header 'Authorization: Bearer [[SEU_TOKEN_JWT]]'\n```"
              }
            },
            {
              "name": "testes",
              "item": [{
                "name": "error_user_bank_not_found_404",
                "request": {
                  "method": "DELETE",
                  "header": [{ "key": "Accept", "value": "application/json" }, { "key": "Authorization", "value": "Bearer {{bearer_token_core}}" }],
                  "url": {
                    "raw": "{{host_core}}:{{host_port_core}}/api/v1/banks/:id",
                    "host": ["{{host_core}}"],
                    "port": "{{host_port_core}}",
                    "path": ["api", "v1", "banks", ":id"],
                    "variable": [{ "key": "id", "value": "999999" }]
                  },
                  "description": "**Error Enum**: `[[ApiErrorsEnum]].DELETEUSERBANKASYNC_CORESERVICE_404_USER_BANK_NOT_FOUND`\n**Expected**: `404 Not Found`\n### cURL\n```bash\ncurl --location --request DELETE 'http://localhost:5000/api/v1/banks/999999' --header 'Authorization: Bearer [[SEU_TOKEN_JWT]]'\n```"
                }
              }]
            }
          ]
        }]
      }]
    }]
  }]
}
```
*(For query params, include `"query": [{ "key": "page", "value": "{{default_page}}" }]` matching `?page={{default_page}}` in `raw`.)*

**Granular Fallback Flat Payload (`createCollectionRequest` / `updateCollectionRequest`)**:
```json
{
  "name": "error_invalid_bank_code_400",
  "method": "POST",
  "url": "{{host_core}}:{{host_port_core}}/api/public/v1/User/banks",
  "folder": "[[testes_folder_id]]",
  "headerData": [{ "key": "Content-Type", "value": "application/json", "type": "text" }],
  "queryParams": [],
  "dataMode": "raw",
  "rawModeData": "{\"bankCode\":\"INVALID\"}",
  "dataOptions": { "raw": { "language": "json" } },
  "description": "**Error Enum**: `...` | **Expected**: `400`\n### cURL\n```bash\n...\n```"
}
```

---

## Execution Protocol
1. **Inspect**: Check git diff, route handlers, DTOs, Validators, Services, Error Enums, and safe config files for localhost port (never `.env*` / `mcp_secrets.env`).
2. **Resolve Internally (No Prompting)**: Build workspace name, `LOCAL` vars, single-segment folder chain (`[[module]] -> [[route segments]] -> [[action_name]]`), `success` payload + non-idempotency note, full `error_*` list, and contextual `stress_*` list.
3. **Sync Workspace & `LOCAL` Env**: `getWorkspaces`/`createWorkspace`, `getEnvironments` (`name == "LOCAL"` only), `createEnvironment` or `getEnvironment("LOCAL")` + non-destructive `putEnvironment`/`updateEnvironment`, and `getCollections`/`getCollection`.
4. **Pre-Upsert URL Gate**: Assert in memory that 100% of outgoing requests (`success`, `error_*`, `stress_*`, and preserved existing requests) carry non-empty valid URLs matching the active tool schema.
5. **Upsert Autonomously**: Walk/reuse folders case-insensitively (`replace(/\/+$/, "").toLowerCase()`), preserve unrelated items verbatim, and persist via **one** `createCollection`/`putCollection` (or continuous granular fallback without prompts).
6. **Post-Upsert Read-Only Audit & Stop**: Inspect persisted requests via `getCollection`/`getCollectionRequest`. If any item has an empty URL, immediately repair via `putCollection`/`updateCollectionRequest` and re-verify. **Stop** without executing any HTTP request, and report workspace, `LOCAL` env status, `->` folder chains, request list, URL audit count (`N/N`), and creation-only confirmation.
