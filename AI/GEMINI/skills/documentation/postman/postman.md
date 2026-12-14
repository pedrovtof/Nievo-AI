---
name: postman
description: >-
  Standards and Postman MCP workflow for synchronizing newly created or
  modified HTTP endpoints to Postman workspaces, maintaining a workspace LOCAL
  environment (auto-created if absent) with reusable variables (host_<module>,
  host_port_<module>, bearer_token_<module>, default_page, default_page_size),
  true nested single-segment Postman folder hierarchies (<module> ->
  <route segments> -> <action_name> with zero slashes in folder names,
  case-insensitive deduplication, and no HTTP-verb folders), cURL-documented
  success requests (with non-idempotency notes), and /testes/ ENUM-driven error
  (error_<enum_name>_<status>) and stress (stress_<scenario>_<status>)
  requests — enforcing mandatory non-empty request URLs (Collection v2.1.0
  request.url with raw vs. granular top-level url) with pre-upsert validation
  and post-upsert read-only URL verification, executed fully autonomously
  without user review/confirmation gates (preferring atomic Collection v2.1.0
  upserts) and strictly creation-only without executing requests.
---

# Postman Endpoint Synchronization Skill (`postman`)

## 1. Overview & Purpose

This skill defines the standard protocol for automatically registering and updating **Postman** workspaces, the **`LOCAL`** environment with reusable variables, collections, folders, `cURL`-documented `success` requests, and `/testes/` error/pressure test requests whenever an HTTP/REST endpoint is created or modified in any language or framework (`.NET`, `Python`, `Node.js/TypeScript`, `Java`, `Go`, etc.).

It operates primarily when triggered by the documentation workflow ([documentation.md](../documentation.md) / [documentation-admin.md](../../../agents/documentation-admin.md)) — for example, right after endpoint creation or before committing — and may also be invoked directly as a standalone skill.

> [!IMPORTANT]
> **Strict Creation-Only, `LOCAL`-Only Environment, Autonomous Execution & Zero `.env` Boundary**:
> - This skill **ONLY creates and updates** Postman artifacts (workspaces, the `LOCAL` environment, collections, folders, requests, payloads, `cURL` descriptions, and static `pm.test(...)` assertion metadata).
> - **Fully Autonomous / Non-Interactive Execution (No Confirmation Gates)**: Never pause, prompt, or ask the user for review, approval, or confirmation before creating or updating Postman workspaces, the `LOCAL` environment, collections, folders, `success` requests, or `/testes/` (`error_*` / `stress_*`) tests. Execute the full creation-only sync automatically (preferring a single atomic Collection v2.1.0 upsert) and report the summary only at the end.
> - **Strict `LOCAL`-Only Postman Environment Isolation**: This skill may **ONLY** read (`getEnvironment`) and update (`putEnvironment` / `updateEnvironment`) the Postman environment named **`LOCAL`**. It **MUST NEVER** read, inspect, copy variables/tokens from, or modify any other Postman environment (`DEV`, `QA`, `HML`, `HOMOLOG`, `STAGING`, `PROD`, `PRODUCTION`, or any non-`LOCAL` environment).
> - **Zero `.env` Reads**: It **MUST NEVER** read any standard project `.env` file (`.env`, `.env.local`, `.env.development`, `.env.staging`, `.env.production`, `.env.*`, `mcp_secrets.env`).
> - **No Execution / No Runtime Validation**: It **MUST NEVER execute HTTP requests or validate runtime responses**: do **not** run `curl`, `wget`, `httpie`, `Invoke-RestMethod`, `Invoke-WebRequest`, Postman Collection Runner, Newman, MCP `run*` tools, or start local application servers. Runtime validation belongs strictly to the developer or automated test suites (`dotnet test`, `pytest`, etc.), never to `postman`.

---

## 2. Postman MCP Integration & Fallback Channels

When configured, `postman` interacts with Postman through the **`postman`** server bundled inside the project-scoped **`nievo_ai` Docker MCP Gateway** (`.agents/plugins/nievo/mcp_config.json`, reading `postman.postman-api-key` from the project-local `mcp_secrets.env` configured via the [setup](../../setup/setup.md) skill).

> [!NOTE]
> **Tool Name & Prefix Variations**:
> Depending on the active MCP client and server version, Postman MCP tools may appear prefixed by the plugin/gateway name (e.g., `nievo_nievo_ai`) or exposed with slightly different casing/aliases. Always inspect and invoke the exact registered Postman MCP tool names available in the active runtime.

### 2.1 Channel Priority

1. **Channel 1 — Primary (Postman MCP Server)**:
   Use Postman MCP tools to inspect existing workspaces/collections and create or update workspaces, collections, folders, and requests directly in Postman.
2. **Channel 2 — Manual / Offline Fallback (When MCP Is Unavailable or Unauthenticated)**:
   If the `postman` MCP server is unavailable or missing `postman.postman-api-key`:
   - **Never** read `.env` or `mcp_secrets.env` to inspect credentials.
   - Notify the user clearly, referencing the [setup](../../setup/setup.md) skill and reminding them to populate `postman.postman-api-key` in their project-local `mcp_secrets.env`.
   - Generate and present a ready-to-import **`LOCAL` Postman Environment JSON** alongside the **Postman Collection v2.1.0 JSON** artifact and complete **`cURL`** commands for `success` and every `/testes/*` item so nothing is lost.

### 2.2 Capability-to-Tool Mapping

| Capability | Primary Postman MCP Tool(s) | Purpose in `postman` Skill |
| :--- | :--- | :--- |
| **List workspaces** | `getWorkspaces` | Check whether a workspace matching the project name (e.g., `Nievo-portal`) already exists. |
| **Create workspace** | `createWorkspace` | Create the project workspace automatically when absent (`type: "personal"` or `"team"` per project context). |
| **Manage `LOCAL` environment** | `getEnvironments`, `getEnvironment`, `createEnvironment`, `putEnvironment` / `updateEnvironment` | Filter `getEnvironments` strictly for `name == "LOCAL"`; create `LOCAL` if missing, or read **only** `LOCAL` via `getEnvironment` before `putEnvironment` to preserve existing variables. **Never** call `getEnvironment` or mutate any non-`LOCAL` environment. |
| **List & inspect collections / requests (Read-Only)** | `getCollections`, `getCollection`, `getCollectionRequest` | Locate the target collection inside the workspace, inspect existing folders/requests to avoid duplicates, and run the mandatory **post-upsert read-only URL audit** (confirming 100% of created/updated `success`, `error_*`, and `stress_*` items have non-empty URLs without executing any HTTP request). |
| **Create or replace collection (Preferred Atomic Upsert Path)** | `createCollection`, `putCollection` | Build and merge a true nested **Collection v2.1.0** JSON `item` tree where every folder `name` is a single path segment (never containing `/`), deduplicate existing sibling folders case-insensitively (ignoring trailing slashes), group each endpoint under its semantic `<action_name>` folder (`success` + `testes`), populate a valid non-empty `request.url` object (`raw`, `host`, `port`, `path`, plus `query`/`variable` when applicable) on **100% of requests**, preserve all unrelated existing collection items and their `request.url` verbatim from `getCollection`, and persist in **one** `putCollection` (or `createCollection`) call without repetitive per-test prompts. |
| **Create folder hierarchy (Granular Fallback Path)** | `createCollectionFolder` | Fallback path when `putCollection` is unavailable, rejects nested folders, or `getCollection` is truncated due to collection size; create **one single-segment folder per call** chained via the parent folder ID (never passing a slash-joined path like `Core/api/public/v1/User/banks` as a folder `name`), reusing existing folders case-insensitively across `<module> -> <route segments> -> <action_name> -> testes` without asking the user between items. |
| **Create or update requests (Granular Fallback Path)** | `createCollectionRequest`, `updateCollectionRequest` | Fallback path when `putCollection` is unavailable or `getCollection` is truncated; create or update `success`, `error_<enum_name>_<expected_status>`, and `stress_<scenario>_<expected_status>` items continuously without user confirmation gates using the **Postman Collection Requests API flat schema** (top-level non-empty `url` string, `method`, `folder`/`folderId`, `headerData`/`headers`, `queryParams`, `dataMode`, `rawModeData` — strictly matching the active MCP tool schema and **never** wrapping fields in a Collection v2.1.0 `request: { ... }` object when flat fields are expected). |

### 2.3 Forbidden Tools, Commands & Environment Reads

The following operations are **strictly prohibited** inside this skill:
- Reading or modifying any non-`LOCAL` Postman environment: **never** call `getEnvironment`, `putEnvironment`, `updateEnvironment`, or `deleteEnvironment` on `DEV`, `QA`, `HML`, `HOMOLOG`, `STAGING`, `PROD`, `PRODUCTION`, or any environment whose `name` is not `"LOCAL"`.
- Reading standard project `.env` files: **never** read `.env`, `.env.local`, `.env.development`, `.env.staging`, `.env.production`, `.env.*`, or `mcp_secrets.env`.
- Postman MCP execution/monitoring tools: `runCollection`, `runMonitor`, `createMonitor` (for live execution), or any runner trigger.
- Shell HTTP clients: `curl`, `wget`, `http`, `Invoke-RestMethod`, `Invoke-WebRequest`, Python `requests`/`httpx`, Node `fetch`.
- Local server startup/probing commands intended to hit endpoints (`dotnet run`, `uvicorn`, `npm run dev`, etc.).

---

## 3. End-to-End Workflow Flowchart

```mermaid
flowchart TD
    start(["Start: Endpoint Created or Modified"]) --> inspect["1. Inspect Git Diff, Routes, DTOs, Validators, Services & Error Enums"]
    inspect --> resolve_ws["2. Resolve Project Workspace Name and Safe Localhost Base URL"]
    resolve_ws --> mcp_check{"Postman MCP Available?"}

    mcp_check -- "No" --> fallback["Channel 2: Emit Collection v2.1.0 JSON + cURLs (Remind setup Skill)"]
    fallback --> finish

    mcp_check -- "Yes" --> ws_exists{"Workspace Exists in getWorkspaces?"}
    ws_exists -- "No" --> create_ws["3A. Create Workspace via createWorkspace"]
    ws_exists -- "Yes" --> env_check{"LOCAL Env Exists in getEnvironments? (Filter Strictly name == LOCAL)"}
    create_ws --> env_check

    env_check -- "No" --> create_env["3B. Create LOCAL Environment with Reusable Variables"]
    env_check -- "Yes" --> merge_env["3C. Read ONLY LOCAL via getEnvironment & Non-Destructively Merge Missing Reusable Vars"]
    create_env --> resolve_col["4. Inspect Collections & Resolve Nested Chain (module -> route segments -> action_name, Case-Insensitive Deduplication)"]
    merge_env --> resolve_col

    resolve_col --> pre_url_check["5. Pre-Upsert Validation: Assert Non-Empty URL on 100% of Requests (success + every error_* & stress_*)"]
    pre_url_check --> atomic_check{"Atomic putCollection / createCollection Available?"}
    atomic_check -- "Yes (Preferred)" --> batch_upsert["6A. Batch Merge Nested Single-Segment Tree & Upsert Collection Atomically (Collection v2.1.0 request.url.raw, Zero Prompts)"]
    atomic_check -- "No / Truncated Fallback" --> fallback_tree["6B. Autonomous Granular Upsert: One Folder Segment per Call + Flat Schema Top-Level url (Zero Prompts)"]
    batch_upsert --> post_audit["7. Post-Upsert Read-Only URL Audit via getCollection / getCollectionRequest (Zero HTTP Execution)"]
    fallback_tree --> post_audit
    post_audit --> url_ok{"All Persisted Requests Have Non-Empty URL?"}
    url_ok -- "No" --> repair_url["7B. Auto-Repair Missing URL via putCollection / updateCollectionRequest"]
    repair_url --> post_audit
    url_ok -- "Yes" --> finish(["End: Report Workspace, LOCAL Env, Paths, URL Audit & cURLs (No Execution)"])
```

---

## 4. Context Resolution & Hierarchy Mapping Rules (Language-Agnostic)

### 4.1 Project Workspace Resolution

- Derive the Postman **Workspace** name directly from the project/repository context (e.g., repository folder name, Git remote repo name, solution/package root such as `Nievo-portal`).
- Query `getWorkspaces` (case-insensitive normalization check to avoid duplicate workspaces such as `nievo-portal` vs. `Nievo-portal`).
- If no matching workspace exists, create it automatically via `createWorkspace` before creating any collection or folder.

### 4.2 Language-Agnostic Module Root Folder (`<module>`)

Every endpoint lives under a top-level single-segment root folder equivalent to its bounded module/project name (`<module>`, never containing `/` or `./` in the Postman folder `name`), **regardless of programming language or framework**, by stripping the project/workspace prefix and generic structural directories (`src`, `apps`, `services`, `packages`, `Code`, `modules`):

| Stack / Language | Raw Project / Package / Directory | Resolved Postman Root Folder |
| :--- | :--- | :--- |
| **.NET** | `Nievo.Portal.Core`, `Code/Nievo.Portal.Core` | `core` *(or existing `Core` if already present)* |
| **.NET** | `Nievo.Portal.Auth.Api` | `auth` *(or `auth_api` if distinct sub-APIs exist)* |
| **Python (FastAPI / Django / Flask)** | `services/core`, `apps/billing`, `nievo_portal/core` | `core`, `billing` |
| **Node.js / TypeScript (NestJS / Express)** | `apps/core`, `packages/payments`, `nievo-portal-core` | `core`, `payments` |
| **Java / Kotlin (Spring Boot)** | `com.nievo.portal.core`, `modules/core` | `core` |
| **Go** | `cmd/core`, `internal/core`, `services/core` | `core` |

*(Match existing root folder names **case-insensitively** — e.g., if the collection already has `Core`, reuse that `Core` folder rather than creating a second `core` sibling. For single-module repositories where no sub-module segmentation exists, use `api` or the primary service folder name consistently.)*

### 4.3 Collection vs. Module Folder Handling

1. **Default Layout**: Inside Workspace `<ProjectName>`, locate or create the collection `<ProjectName>` (e.g., `Nievo-portal`), then build a true nested chain of single-segment folders starting at `<module>` (`core` -> `api` -> `public` -> `v1` -> `User` -> `banks` -> `create_user_bank`).
2. **Compatibility Layout**: If the target workspace already contains a dedicated collection matching `<module>` (case-insensitive, e.g., a collection named `Core` or `core`), reuse that collection and start the route-segment folder chain directly at its root (`api` -> `public` -> `v1` -> `User` -> `banks` -> `create_user_bank`) to avoid redundant `core -> core` nesting.

### 4.4 Strict Nested Folder Chain, Deduplication & Semantic Action Folders (Zero Slashes, Zero HTTP-Verb Folders)

Follow these four non-negotiable structural rules whenever building or updating Postman folders:

1. **True Nested Single-Segment Folder Chain (Zero `/` in Folder Names)**:
   - Normalize the endpoint's full HTTP route (combining controller/router prefix + action route, trimming leading/trailing `/`), split on `/`, and drop empty segments.
   - Represent **each segment** as its own nested Postman folder object (`{ "name": "<segment>", "item": [...] }`), creating a real folder chain: `<module>` -> `api` -> `public` -> `v1` -> `User` -> `banks` -> `create_user_bank`.
   - **Strictly forbidden**: Never create any Postman folder whose `name` contains a `/` character (e.g., `Core/api/public/v1/Payment/XXXX`, `Core/api/public/v1/User/banks/`, or `Core/api/public/v1/User/banks/POST/`).
2. **Case-Insensitive & Trailing-Slash Folder Deduplication**:
   - Before creating any folder at **any** nesting level, inspect the parent node's `item` array and normalize existing folder names by trimming trailing `/` and comparing case-insensitively (`name.replace(/\/+$/, "").toLowerCase()`).
   - Always reuse the matching existing folder node (e.g., `core` matches `Core`, `payment` matches `Payment`, `banks` matches `banks/`) so duplicate sibling folders differing only by casing or trailing slashes are never created.
3. **Semantic `<action_name>` Leaf Folder (No HTTP-Verb Folders)**:
   - Place every endpoint inside a dedicated lowercase `snake_case` semantic action folder (`<action_name>`, e.g., `create_user_bank`, `delete_user_bank`, `list_user_banks`, `update_user_bank`), derived from the controller/handler operation name (stripping framework suffixes like `Async` and redundant HTTP-verb noise when appropriate).
   - When multiple HTTP methods share the same route path (e.g., `POST /api/public/v1/User/banks` and `DELETE /api/public/v1/User/banks`), they **MUST** live as sibling `<action_name>` folders (`create_user_bank` and `delete_user_bank`) inside the **same** shared resource folder (`banks`).
   - **Strictly forbidden**: Never create folders named after HTTP verbs (`GET`, `POST`, `PUT`, `PATCH`, `DELETE`), and never place one endpoint directly in `banks/` while placing a sibling endpoint in `banks/POST/`.
   - For routes with trailing path parameters (e.g., `/api/public/v1/User/banks/{id}`), place the semantic `<action_name>` folder under the shared resource folder (`banks` -> `get_user_bank` / `delete_user_bank`) unless the existing collection already nests under `{id}` (reuse existing conventions without duplicating).
4. **Endpoint Leaf Contents (`success` + `testes`)**:
   - Inside `<action_name>`, create the `success` request and the nested `testes` subfolder (containing `error_<enum_name>_<expected_status>` and `stress_<scenario>_<expected_status>`).
   - If an existing `<action_name>` folder already contains a `test` or `testes` subfolder (case-insensitive), reuse that existing subfolder rather than creating a duplicate.

#### Anti-Patterns (Wrong) vs. Canonical Structure (Correct)

| Pattern | Status | Resulting Structure |
| :--- | :--- | :--- |
| Slash-joined folder `name` | **WRONG** | Single flat folder named `Core/api/public/v1/Payment/XXXX` |
| Trailing slash + HTTP-verb split | **WRONG** | Two sibling folders `Core/api/public/v1/User/banks/` and `Core/api/public/v1/User/banks/POST/` |
| Nested chain + shared resource + semantic `<action_name>` | **CORRECT** | `core` -> `api` -> `public` -> `v1` -> `User` -> `banks` -> `create_user_bank` -> (`success`, `testes` -> `...`)<br>`core` -> `api` -> `public` -> `v1` -> `User` -> `banks` -> `delete_user_bank` -> (`success`, `testes` -> `...`) |

#### Collection v2.1.0 JSON Nesting Shape (Mandatory Complete Pattern — Every Request Includes Non-Empty `request.url`)

> [!IMPORTANT]
> **Never emit skeleton request items without `request.url`**: Every request inside `item[]` — both `success` and **every** item inside `testes` — **MUST** carry a complete, non-empty `request.url` object (with `raw` populated), `method`, `header`, `body` (when applicable), and `description`.

```json
{
  "name": "core",
  "item": [
    {
      "name": "api",
      "item": [
        {
          "name": "public",
          "item": [
            {
              "name": "v1",
              "item": [
                {
                  "name": "User",
                  "item": [
                    {
                      "name": "banks",
                      "item": [
                        {
                          "name": "create_user_bank",
                          "item": [
                            {
                              "name": "success",
                              "request": {
                                "method": "POST",
                                "header": [
                                  { "key": "Content-Type", "value": "application/json" },
                                  { "key": "Accept", "value": "application/json" },
                                  { "key": "Authorization", "value": "Bearer {{bearer_token_core}}" }
                                ],
                                "url": {
                                  "raw": "{{host_core}}:{{host_port_core}}/api/public/v1/User/banks",
                                  "host": ["{{host_core}}"],
                                  "port": "{{host_port_core}}",
                                  "path": ["api", "public", "v1", "User", "banks"]
                                },
                                "body": {
                                  "mode": "raw",
                                  "raw": "{\n  \"bankCode\": \"001\",\n  \"agency\": \"1234\",\n  \"accountNumber\": \"56789-0\"\n}",
                                  "options": { "raw": { "language": "json" } }
                                },
                                "description": "**Endpoint**: `POST /api/public/v1/User/banks`\n**Environment (`LOCAL`)**: `host_core`, `host_port_core`, `bearer_token_core`\n**Expected Success Status**: `201 Created`\n\n> **Execution Note (Non-Idempotent Endpoint)**: Succeeds on first run; rotate `accountNumber` or clean up the test record before repeating.\n\n### cURL\n```bash\ncurl --location 'http://localhost:5000/api/public/v1/User/banks' \\\n  --header 'Content-Type: application/json' \\\n  --header 'Accept: application/json' \\\n  --header 'Authorization: Bearer <SEU_TOKEN_JWT>' \\\n  --data-raw '{\"bankCode\":\"001\",\"agency\":\"1234\",\"accountNumber\":\"56789-0\"}'\n```"
                              }
                            },
                            {
                              "name": "testes",
                              "item": [
                                {
                                  "name": "error_invalid_bank_code_400",
                                  "request": {
                                    "method": "POST",
                                    "header": [
                                      { "key": "Content-Type", "value": "application/json" },
                                      { "key": "Accept", "value": "application/json" },
                                      { "key": "Authorization", "value": "Bearer {{bearer_token_core}}" }
                                    ],
                                    "url": {
                                      "raw": "{{host_core}}:{{host_port_core}}/api/public/v1/User/banks",
                                      "host": ["{{host_core}}"],
                                      "port": "{{host_port_core}}",
                                      "path": ["api", "public", "v1", "User", "banks"]
                                    },
                                    "body": {
                                      "mode": "raw",
                                      "raw": "{\n  \"bankCode\": \"INVALID\",\n  \"agency\": \"1234\",\n  \"accountNumber\": \"56789-0\"\n}",
                                      "options": { "raw": { "language": "json" } }
                                    },
                                    "description": "**Error Enum**: `EnumErrosApi.POSTCREATEUSERBANKASYNC_CORESERVICE_400_INVALID_BANK_CODE`\n**Expected Status**: `400 Bad Request`\n\n### cURL\n```bash\ncurl --location 'http://localhost:5000/api/public/v1/User/banks' \\\n  --header 'Content-Type: application/json' \\\n  --header 'Accept: application/json' \\\n  --header 'Authorization: Bearer <SEU_TOKEN_JWT>' \\\n  --data-raw '{\"bankCode\":\"INVALID\",\"agency\":\"1234\",\"accountNumber\":\"56789-0\"}'\n```"
                                  }
                                }
                              ]
                            }
                          ]
                        },
                        {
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
                                  "raw": "{{host_core}}:{{host_port_core}}/api/public/v1/User/banks/:id",
                                  "host": ["{{host_core}}"],
                                  "port": "{{host_port_core}}",
                                  "path": ["api", "public", "v1", "User", "banks", ":id"],
                                  "variable": [
                                    { "key": "id", "value": "1" }
                                  ]
                                },
                                "description": "**Endpoint**: `DELETE /api/public/v1/User/banks/{id}`\n**Environment (`LOCAL`)**: `host_core`, `host_port_core`, `bearer_token_core`\n**Expected Success Status**: `200 OK`\n\n> **Execution Note (Non-Idempotent Endpoint)**: Succeeds on first run while bank record `1` is active; subsequent runs return `error_user_bank_not_found_404`.\n\n### cURL\n```bash\ncurl --location --request DELETE 'http://localhost:5000/api/public/v1/User/banks/1' \\\n  --header 'Accept: application/json' \\\n  --header 'Authorization: Bearer <SEU_TOKEN_JWT>'\n```"
                              }
                            },
                            {
                              "name": "testes",
                              "item": [
                                {
                                  "name": "error_user_bank_not_found_404",
                                  "request": {
                                    "method": "DELETE",
                                    "header": [
                                      { "key": "Accept", "value": "application/json" },
                                      { "key": "Authorization", "value": "Bearer {{bearer_token_core}}" }
                                    ],
                                    "url": {
                                      "raw": "{{host_core}}:{{host_port_core}}/api/public/v1/User/banks/:id",
                                      "host": ["{{host_core}}"],
                                      "port": "{{host_port_core}}",
                                      "path": ["api", "public", "v1", "User", "banks", ":id"],
                                      "variable": [
                                        { "key": "id", "value": "999999" }
                                      ]
                                    },
                                    "description": "**Error Enum**: `EnumErrosApi.DELETEUSERBANKASYNC_CORESERVICE_404_USER_BANK_NOT_FOUND`\n**Expected Status**: `404 Not Found`\n\n### cURL\n```bash\ncurl --location --request DELETE 'http://localhost:5000/api/public/v1/User/banks/999999' \\\n  --header 'Accept: application/json' \\\n  --header 'Authorization: Bearer <SEU_TOKEN_JWT>'\n```"
                                  }
                                }
                              ]
                            }
                          ]
                        }
                      ]
                    }
                  ]
                }
              ]
            }
          ]
        }
      ]
    }
  ]
}
```

### 4.5 `LOCAL` Environment & Reusable Variables Standard (Safe Config Only)

Every endpoint registered in Postman **MUST** rely on reusable variables stored in the workspace's **`LOCAL`** environment (using Postman double-brace syntax `{{variable_name}}`).

#### 4.5.1 Auto-Create & Non-Destructively Merge `LOCAL`
1. Query `getEnvironments` in the target workspace and filter strictly for the environment where `name == "LOCAL"`.
2. If **`LOCAL`** does not exist in the workspace, create it automatically via `createEnvironment` (`name: "LOCAL"`).
3. If **`LOCAL`** already exists, **always** fetch its full current definition via `getEnvironment` before calling `putEnvironment` or `updateEnvironment`, append **only missing** reusable variables, and **never** overwrite or delete existing variables or values already populated by the developer (such as `bearer_token_core` or custom local ports).
4. **Strict `LOCAL`-Only Read Boundary**: Ignore every non-`LOCAL` environment returned in `getEnvironments` metadata. **NEVER** invoke `getEnvironment`, inspect variables/tokens, or call `putEnvironment`/`updateEnvironment` on `DEV`, `QA`, `HML`, `HOMOLOG`, `STAGING`, `PROD`, `PRODUCTION`, or any environment other than `LOCAL`.

#### 4.5.2 Localhost Port Discovery & Standard Reusable Variables
Discover the local host/port strictly from non-secret configuration files (**never** read `.env`, `.env.local`, `.env.development`, `.env.staging`, `.env.production`, `.env.*`, or `mcp_secrets.env`):
- **Allowed inspection sources**:
  - `.NET`: `Properties/launchSettings.json`, `appsettings.Development.json`, `Program.cs` / `Startup.cs`
  - **Containers / Tooling**: `docker-compose.yml`, `Makefile`, `Dockerfile`
  - **Node / Python / Java / Go**: `package.json`, `pyproject.toml`, `application.yml`, `env-example.txt` / `.env-example`
- **Stack Default Fallbacks** (when no explicit local port is declared):
  - `.NET`: `5000` (or `5001` / `launchSettings.json` port)
  - `Python`: `8000`
  - `Node.js / TypeScript`: `3000`
  - `Java / Go`: `8080`

Create and reference these reusable variables in **`LOCAL`** (using lowercase `snake_case` and `<module>` matching the normalized module name, e.g., `core`, `auth`, `billing`):

| Variable Name Pattern | Type | Default / Initial Value | When to Create & Use |
| :--- | :--- | :--- | :--- |
| `host_<module>` | `default` | `http://localhost` *(or `https://localhost`)* | Always create for the module so requests use `{{host_<module>}}`. |
| `host_port_<module>` *(or existing `host_port`)* | `default` | Discovered local port (e.g., `5000`) | Always create for the module; if the workspace's `LOCAL` env already standardizes on a shared `host_port`, reuse `{{host_port}}` instead of duplicating it. |
| `bearer_token_<module>` | `secret` | `<SEU_TOKEN_JWT>` | Always create when any endpoint in the module uses Bearer/JWT auth, and use `Authorization: Bearer {{bearer_token_<module>}}` across protected requests. |
| `api_key_<module>` / `tenant_id_<module>` | `secret` / `default` | Non-secret placeholder | Create only when a custom header/key is shared across multiple endpoints of that module. |
| `default_page` | `default` | `1` | Create and use in paginated/search endpoints (`?page={{default_page}}`). |
| `default_page_size` | `default` | `10` | Create and use in paginated/search endpoints (`&page_size={{default_page_size}}`). |
| `default_active` / `default_sort_order` | `default` | `true` / `asc` *(or codebase default)* | Create only when the query filter is a standard cross-endpoint search convention in the project. |

**Canonical URL & Header Example**:
```text
GET {{host_core}}:{{host_port_core}}/admin/private/users-list?page={{default_page}}&page_size={{default_page_size}}
Authorization: Bearer {{bearer_token_core}}
```
*(In the request's `cURL` documentation inside `description`, expand `localhost:<port>` concretely so the snippet works directly in a terminal without Postman variable resolution, while keeping `<SEU_TOKEN_JWT>` as a safe placeholder.)*

#### 4.5.3 Reusable vs. Specific Values (No Over-Parametrization)
- **Use `LOCAL` variables ONLY for shared/reusable context**: host, port, module auth tokens/headers, and common cross-endpoint query defaults (`default_page`, `default_page_size`).
- **Keep endpoint-specific values LITERAL in the request**: never pollute `LOCAL` with one-off payloads or domain fields such as `name`, `email`, `cpf`, `amount`, `roleId`, single-endpoint filters, invalid error triggers in `/testes/error_*`, or oversized payloads in `/testes/stress_*`.
- **`/testes/` variable usage**: Error and stress requests still reference `{{host_<module>}}:{{host_port_<module>}}` and `{{bearer_token_<module>}}` from `LOCAL` — except authentication-failure tests (such as `error_unauthorized_401`), which intentionally omit the `Authorization` header or send a literal invalid token.

### 4.6 Canonical Hierarchy Example (`Nievo-portal`)

```text
Workspace: Nievo-portal
└── Collection: Nievo-portal
    └── core/
        └── api/
            └── public/
                └── v1/
                    └── User/
                        └── banks/
                            ├── create_user_bank/
                            │   ├── success
                            │   └── testes/
                            │       ├── error_invalid_bank_code_400
                            │       ├── error_bank_account_already_exists_400
                            │       ├── error_unauthorized_401
                            │       ├── error_forbidden_403
                            │       ├── stress_oversized_payload_400
                            │       └── stress_concurrent_duplicate_400
                            └── delete_user_bank/
                                ├── success
                                └── testes/
                                    ├── error_user_bank_not_found_404
                                    ├── error_unauthorized_401
                                    ├── error_forbidden_403
                                    └── stress_concurrent_duplicate_404
```

---

## 5. Request Item, Mandatory URL Schema & Naming Specifications

> [!IMPORTANT]
> **Mandatory Non-Empty URL Rule (100% of Requests — `success`, Every `error_*` & Every `stress_*`)**:
> Every single Postman request item created or updated by this skill **MUST** declare an explicit, complete, non-empty URL matching the exact schema of the active MCP tool (see **Section 5.4**). **NEVER** omit `url`, **NEVER** leave `url` or `url.raw` empty (`""`, `{}`, `null`), **NEVER** assume `/testes/` items inherit `url` from `success`, and **NEVER** rely solely on the `cURL` block inside `description` (Postman does not populate the request URL bar from `description`).

### 5.1 Happy-Path Request: `success`

Every endpoint `<action_name>` folder **MUST** contain a request named exactly **`success`** (lowercase).

1. **Method & Explicit Mandatory URL**: Exact HTTP verb (`GET`, `POST`, `PUT`, `PATCH`, `DELETE`) and an explicit, non-empty `LOCAL`-parameterized URL matching Section 5.4 (`request.url` with non-empty `raw`, `host`, `port`, `path`, plus `query`/`variable` in Collection v2.1.0; or non-empty top-level `url` string + `queryParams` in granular `createCollectionRequest` / `updateCollectionRequest`), e.g., `{{host_core}}:{{host_port_core}}/public/admin/user/v1/create` or `{{host_core}}:{{host_port_core}}/admin/private/users-list?page={{default_page}}&page_size={{default_page_size}}`, keeping endpoint-specific params literal. Never place the URL only in the `cURL` description.
2. **Headers & Auth**:
   - Include `Content-Type: application/json` (or `multipart/form-data` if file upload) and `Accept: application/json`.
   - If the endpoint requires authorization (`[Authorize]`, JWT bearer, API key header), reference the `LOCAL` environment variable (`Authorization: Bearer {{bearer_token_<module>}}`) — **never** real tokens.
3. **Request Body**: Valid, realistic literal JSON payload adhering strictly to every field, type, format, and validation constraint in the endpoint's Request DTO / Validator / Schema (do **not** create `LOCAL` variables for specific body fields).
4. **Mandatory Description Block (Contract + `LOCAL` Variables + `cURL` + Non-Idempotency Caveat)**:
   The Postman request `description` **MUST** include:
   - Endpoint summary, required `LOCAL` environment variables (`host_<module>`, `host_port_<module>`, `bearer_token_<module>`, and `default_page`/`default_page_size` if paginated), expected success HTTP status (e.g., `201 Created` or `200 OK`), and expected Response contract shape.
   - Complete, copy-pasteable **`cURL`** command targeting `http://localhost:<port>` with all headers and payload.
   - **Non-Idempotency / First-Run Execution Note (Mandatory for Mutating Unique-State Endpoints)**:
     Whenever calling the endpoint with the same payload cannot succeed repeatedly (for example, `create` user with unique email/document/username, single-use token confirmation, or `DELETE` on a fixed ID), explicitly document this caveat in the request description:
     - State clearly that the request is guaranteed to succeed on the **first execution** against clean state, and explain which field(s) must be rotated (e.g., `email`, `cpf`, `{{$guid}}` / `{{$timestamp}}`) or which prerequisite/cleanup is required for subsequent runs.

Example **`success`** description snippet (Postman Request URL: `{{host_core}}:{{host_port_core}}/public/admin/user/v1/create`, Header: `Authorization: Bearer {{bearer_token_core}}`):

````markdown
**Endpoint**: `POST /public/admin/user/v1/create`  
**Environment (`LOCAL`)**: `host_core`, `host_port_core`, `bearer_token_core`  
**Expected Success Status**: `201 Created` (Contract: `ResponseApiSucess<PostCreateUserResponse>`)

> **Execution Note (Non-Idempotent Endpoint)**: Because this endpoint creates a user with unique `email`/`document` constraints, sending this fixed payload repeatedly will succeed only on the **first run** and return `error_user_already_exists_400` on subsequent attempts. To repeat a successful call, update `email`/`document` (or use Postman dynamic variables such as `user_{{$timestamp}}@nievo.test`) or reset the test record.

### cURL
```bash
curl --location 'http://localhost:5000/public/admin/user/v1/create' \
  --header 'Content-Type: application/json' \
  --header 'Authorization: Bearer <SEU_TOKEN_JWT>' \
  --data-raw '{
    "name": "Maria Silva",
    "email": "maria.silva@nievo.test",
    "roleId": 1
  }'
```
````

---

### 5.2 Subfolder `/testes/` — Application Error Requests (`error_<enum_name>_<expected_status>`)

Inside every endpoint `<action_name>` folder, create a subfolder named exactly **`testes`** (or reuse an existing `testes` / `test` subfolder case-insensitively if already present).

#### Mandatory Naming Convention
Every error handled by the endpoint (validation, domain/service rule, authentication/authorization, database conflict, external failure) **MUST** have a dedicated request named:

```text
error_<enum_name>_<expected_status>
```

- **Prefix**: `error`
- **Error Identifier (`<enum_name>`)**: Exact error name derived from the application **ENUM**, formatted in lowercase `snake_case`.
- **Expected Status (`<expected_status>`)**: Exact HTTP status code returned by the endpoint (`400`, `401`, `403`, `404`, `409`, `422`, `500`, etc.).
- **Canonical Example**: `USER_ALREADY_EXISTS` returning HTTP `400` -> **`error_user_already_exists_400`**.

#### Enum Normalization Rule (NIEVO `.NET` `EnumErrosApi` & Multi-Stack Enums)
- In NIEVO `.NET` projects, `EnumErrosApi` members follow `<ENDPOINT>_<SERVICE>_<HTTP_STATUS>_<ERROR_NAME>` (for example, `POSTCREATEUSERASYNC_CORESERVICE_400_USER_ALREADY_EXISTS`).
  - Strip the `<ENDPOINT>_<SERVICE>_<HTTP_STATUS>_` prefix so the request name remains concise and matches the pattern `error_<enum_name>_<expected_status>` -> `error_user_already_exists_400`.
  - Always record the **full original Enum symbol** (`EnumErrosApi.POSTCREATEUSERASYNC_CORESERVICE_400_USER_ALREADY_EXISTS`), its **numeric code**, and its **`[Description]` message** inside the Postman request `description`.
- In other languages/frameworks (`Python Enum`, `TypeScript enum`, `Java enum`, `Go const iota` / error codes): convert the canonical error enum symbol directly to lowercase `snake_case` after `error_` and append `_<expected_status>`.
- If an endpoint handles an HTTP error without an explicit enum member yet (e.g., framework middleware `[Authorize]` -> `401` / `403`), use `error_unauthorized_401` / `error_forbidden_403` and note the middleware source in the description.

#### Required Content for Each `error_*` Request
1. **100% Error Coverage**: Inspect FluentValidation rules, controller attributes/filters, service guards, and repository/model error branches to ensure **every** error scenario has its own request in `/testes/`.
2. **Explicit Mandatory Non-Empty URL (Zero Implicit Inheritance)**: **Every** `error_*` request — including authentication/authorization failures (`error_unauthorized_401`, `error_forbidden_403`), not-found errors (`404`), validation errors (`400`, `422`), conflicts (`409`), and server errors (`500`) — **MUST** explicitly declare its own complete, non-empty `url` matching Section 5.4 (`request.url` with `raw`, `host`, `port`, `path`, plus `query`/`variable` for Collection v2.1.0; or top-level non-empty `url` + `queryParams` for granular `createCollectionRequest` / `updateCollectionRequest`). **Never** omit `url`, **never** assume inheritance from `success`, and **never** put the URL only inside the `cURL` block in `description`.
3. **Reuse `LOCAL` Infrastructure Vars + Literal Trigger Input**: Use `{{host_<module>}}:{{host_port_<module>}}` (and `{{bearer_token_<module>}}` unless testing `401`/`403` auth failure), while keeping the exact invalid field, nonexistent `:id` path variable, invalid query parameter (mirrored in both `url.raw` and `url.query` / `queryParams`), or duplicate payload literal inside the request (never create `LOCAL` variables for error-trigger data).
4. **Description with `cURL` & Enum Metadata**: Include the original Enum name, numeric error code, expected response message, any precondition (e.g., *"Requires running `success` once first so the user already exists"*), and the complete equivalent **`cURL`** command.
5. **Optional Static Assertion Script (Never Executed)**: You may attach a static Postman `test` event script checking `pm.response.to.have.status(<expected_status>)` and the expected `code` field, strictly as collection metadata without running it.

---

### 5.3 Subfolder `/testes/` — Pressure & Stress Requests (`stress_<scenario>_<expected_status>`)

Inside the same **`/testes/`** subfolder, analyze the endpoint's contract, payload limits, rate/concurrency sensitivity, and database/pagination behavior to create contextual pressure and stress test requests using the pattern:

```text
stress_<scenario>_<expected_status>
```

Choose scenarios that genuinely fit the endpoint type (do not invent irrelevant tests):

| Endpoint Characteristic | Recommended Stress Test Name(s) | Purpose & Runner Configuration Notes |
| :--- | :--- | :--- |
| **JSON Create / Update Payload** | `stress_oversized_payload_400` *(or `_413`)*<br>`stress_max_length_fields_400` | Large JSON array/string exceeding max payload or DTO field length bounds. |
| **Unique Constraint / Idempotency Sensitive** | `stress_concurrent_duplicate_400` *(or `_409`)* | Burst parallel execution (e.g., 10–20 concurrent iterations with fixed unique key) to stress race conditions / unique index locking. |
| **Paginated List / Search (`GET` / `POST`)** | `stress_excessive_page_size_400`<br>`stress_high_frequency_search_200` | Very large `pageSize` / `limit` boundary check and sustained burst read throughput. |
| **Auth / Public / High-Traffic Endpoint** | `stress_rate_limit_exceeded_429` | Rapid burst exceeding rate-limiter threshold (suggest Postman Runner iterations/delay in description). |

Each `stress_*` request **MUST** explicitly declare its own complete, non-empty `url` matching Section 5.4 (never omitted, never inherited from `success`, and never `cURL`-only in `description`), using `{{host_<module>}}:{{host_port_<module>}}` and `{{bearer_token_<module>}}` from `LOCAL` while keeping stress payloads and extreme query parameters literal (e.g., `?page=1&page_size=100000` mirrored in both `url.raw` and `url.query` / `queryParams`). Every `stress_*` item **MUST** also include in its `description`:
- The stress scenario rationale and expected status/behavior.
- Suggested **Postman Collection Runner** parameters (e.g., `Iterations: 50`, `Delay: 0ms`, concurrent runs) for manual execution by the developer.
- Complete equivalent **`cURL`** command.

---

### 5.4 Mandatory Request URL Schema & MCP Tool Payload Alignment (Zero Blank URLs)

Blank request URLs in Postman happen primarily for two reasons: (1) omitting `request.url` or `request.url.raw` in Collection v2.1.0 payloads, or (2) sending nested Collection v2.1.0 `request: { ... }` payloads to the flat **Collection Requests API** (`createCollectionRequest` / `updateCollectionRequest`), which silently ignores unknown nested fields. Follow the exact schema required by the active tool path below.

#### 5.4.1 Collection v2.1.0 Request URL Schema (`createCollection` / `putCollection`)

Every request item (`success`, every `error_*`, and every `stress_*`) in a Collection v2.1.0 `item[]` tree **MUST** define a synchronized `request.url` object with these fields:

| Field | Required? | Format & Rule | Example |
| :--- | :--- | :--- | :--- |
| **`raw`** | **Mandatory (Non-Empty)** | Complete URL string rendered directly by Postman's URL address bar (including `{{host_<module>}}:{{host_port_<module>}}`, route path, and any `?query=...`). **Omitting `raw` or leaving it `""` causes a blank URL in Postman UI.** | `"{{host_core}}:{{host_port_core}}/api/public/v1/User/banks?page={{default_page}}&page_size={{default_page_size}}"` |
| **`host`** | **Mandatory** | Single-element array holding the `LOCAL` host variable without slashes. *(Do not duplicate `protocol` when `host_<module>` already stores `http://localhost` or `https://localhost`.)* | `["{{host_core}}"]` |
| **`port`** | **Mandatory** | String referencing the module port variable (`"{{host_port_<module>}}"` or reused `"{{host_port}}"`). | `"{{host_port_core}}"` |
| **`path`** | **Mandatory** | Ordered array of clean route segments with **zero** leading or trailing `/`. Use `":param"` syntax for path parameters. | `["api", "public", "v1", "User", "banks"]` or `["api", "public", "v1", "User", "banks", ":id"]` |
| **`query`** | Required when query params exist | Array of `{ "key": "...", "value": "..." }` objects mirroring the exact query string present in `raw`. | `[{ "key": "page", "value": "{{default_page}}" }, { "key": "page_size", "value": "{{default_page_size}}" }]` |
| **`variable`** | Required when `:param` exists in `path` | Array of `{ "key": "<param>", "value": "<literal>" }` objects mirroring every `:param` segment in `path` and `raw`. | `[{ "key": "id", "value": "999999" }]` |

**Valid Collection v2.1.0 `request.url` Examples**:

*Example A — Paginated / Query-String Endpoint*:
```json
{
  "url": {
    "raw": "{{host_core}}:{{host_port_core}}/api/public/v1/User/banks?page={{default_page}}&page_size={{default_page_size}}",
    "host": ["{{host_core}}"],
    "port": "{{host_port_core}}",
    "path": ["api", "public", "v1", "User", "banks"],
    "query": [
      { "key": "page", "value": "{{default_page}}" },
      { "key": "page_size", "value": "{{default_page_size}}" }
    ]
  }
}
```

*Example B — Path-Parameter Endpoint (`:id`)*:
```json
{
  "url": {
    "raw": "{{host_core}}:{{host_port_core}}/api/public/v1/User/banks/:id",
    "host": ["{{host_core}}"],
    "port": "{{host_port_core}}",
    "path": ["api", "public", "v1", "User", "banks", ":id"],
    "variable": [
      { "key": "id", "value": "999999" }
    ]
  }
}
```

**Strictly Forbidden Patterns in Collection v2.1.0**:
- Omitting `request.url` on any item (`success`, `error_*`, or `stress_*`).
- Setting `"url": ""`, `"url": {}`, `"url": null`, or `"url": { "host": [...], "path": [...] }` without a non-empty `"raw"` string.
- Putting the URL only inside `request.description` (`cURL` block) while leaving `request.url` blank.
- Stripping, emptying, or normalizing away `request.url` from unrelated existing requests when merging `getCollection` output into `putCollection`.

#### 5.4.2 Granular Fallback Path Schema (`createCollectionRequest` / `updateCollectionRequest`)

When falling back to `createCollectionRequest` or `updateCollectionRequest`, the underlying Postman Collection Requests API (`POST /collections/{collectionId}/requests` and `PUT /collections/{collectionId}/requests/{requestId}`) expects a **flat request payload**, **NOT** a Collection v2.1.0 `{ "request": { ... } }` wrapper.

> [!CAUTION]
> **Root Cause of Silent Blank URLs on Granular Fallback**:
> Passing a Collection v2.1.0 object (`{ "name": "error_...", "request": { "method": "POST", "url": { "raw": "..." } } }`) into a flat `createCollectionRequest` / `updateCollectionRequest` tool causes the API to ignore the unrecognized nested `request` property and save the item with an **empty URL**. Conversely, sending flat fields (`url`, `headerData`, `rawModeData`) inside a `createCollection` / `putCollection` `item[]` without a `request` wrapper drops the URL in Collection v2.1.0. **Always inspect the exact parameter names declared by the active runtime MCP tool schema before calling** (for example, `folder` vs. `folderId`, or `headerData` vs. `headers`).

| Request Field | Collection v2.1.0 (`createCollection` / `putCollection`) | Collection Requests API (`createCollectionRequest` / `updateCollectionRequest`) |
| :--- | :--- | :--- |
| **Target URL** | `item.request.url` object (`raw` **mandatory**, `host`, `port`, `path`, optional `query`, `variable`) | Top-level **`url`** (**mandatory non-empty string**, e.g., `"{{host_core}}:{{host_port_core}}/api/public/v1/User/banks"`) |
| **HTTP Method** | `item.request.method` | Top-level **`method`** (`"GET"`, `"POST"`, `"PUT"`, `"PATCH"`, `"DELETE"`) |
| **Parent Folder** | Nested inside parent folder's `item[]` array | Top-level **`folder`** *(or `folderId`, per active runtime MCP tool schema)* |
| **Headers** | `item.request.header` (`[{ "key", "value" }]`) | Top-level **`headerData`** *(or `headers`, per active tool schema)* (`[{ "key", "value", "type": "text" }]`) |
| **Query Parameters** | `item.request.url.query` (`[{ "key", "value" }]`) | Top-level **`queryParams`** (`[{ "key", "value", "enabled": true }]`) matching the query string in `url` |
| **Path Variables** | `item.request.url.variable` (`[{ "key", "value" }]`) | Top-level **`pathVariableData`** *(when supported by active tool schema; keep `:param` in `url`)* |
| **Raw JSON Body** | `item.request.body`: `{ "mode": "raw", "raw": "...", "options": { "raw": { "language": "json" } } }` | Top-level **`dataMode`**: `"raw"`, **`rawModeData`**: `"..."`, **`dataOptions`**: `{ "raw": { "language": "json" } }` |
| **Description** | `item.request.description` | Top-level **`description`** |

**Valid Granular Fallback Payload Example (`createCollectionRequest` / `updateCollectionRequest` for a `/testes/` item)**:

```json
{
  "name": "error_invalid_bank_code_400",
  "method": "POST",
  "url": "{{host_core}}:{{host_port_core}}/api/public/v1/User/banks",
  "folder": "<testes_folder_id>",
  "headerData": [
    { "key": "Content-Type", "value": "application/json", "type": "text" },
    { "key": "Accept", "value": "application/json", "type": "text" },
    { "key": "Authorization", "value": "Bearer {{bearer_token_core}}", "type": "text" }
  ],
  "queryParams": [],
  "dataMode": "raw",
  "rawModeData": "{\n  \"bankCode\": \"INVALID\",\n  \"agency\": \"1234\",\n  \"accountNumber\": \"56789-0\"\n}",
  "dataOptions": {
    "raw": { "language": "json" }
  },
  "description": "**Error Enum**: `EnumErrosApi.POSTCREATEUSERBANKASYNC_CORESERVICE_400_INVALID_BANK_CODE`\n**Expected Status**: `400 Bad Request`\n\n### cURL\n```bash\ncurl --location 'http://localhost:5000/api/public/v1/User/banks' \\\n  --header 'Content-Type: application/json' \\\n  --header 'Accept: application/json' \\\n  --header 'Authorization: Bearer <SEU_TOKEN_JWT>' \\\n  --data-raw '{\"bankCode\":\"INVALID\",\"agency\":\"1234\",\"accountNumber\":\"56789-0\"}'\n```"
}
```

---

## 6. Step-by-Step Execution Protocol

### Step 1: Inspect Diff & Endpoint Artifacts
1. Inspect active branch changes (`git status --short`, `git diff HEAD`, or target files provided by the user/orchestrator).
2. Read the endpoint's Controller / Route handler, Request DTO, Response DTO, Validator, Service implementation, and Error Enum definitions (`EnumErrosApi.cs` or language equivalent).
3. Inspect safe non-secret config files (`launchSettings.json`, `appsettings.Development.json`, `docker-compose.yml`, `env-example.txt`, etc.) to resolve the `localhost` port and base path. **Never read `.env` or `mcp_secrets.env`.**

### Step 2: Build Endpoint Synchronization Matrix (Internal Only — Never Pause for Review)
Compute this matrix internally without printing a confirmation prompt or asking the user for approval before creating `success`, `error_*`, or `stress_*` tests; proceed immediately to Step 3. List internally for each changed/new endpoint:
- **Workspace Name** (e.g., `Nievo-portal`)
- **`LOCAL` Environment Variables to Ensure**: reusable variables only (`host_<module>`, `host_port_<module>`, `bearer_token_<module>`, and `default_page`/`default_page_size` if paginated/search — never endpoint-specific fields)
- **Collection & Nested Folder Chain**: Ordered array of single-segment folder names with zero `/` characters (e.g., `Nievo-portal` -> `["core", "api", "public", "v1", "User", "banks", "create_user_bank"]`)
- **HTTP Method + `{{host_*}}:{{host_port_*}}` URL + Auth Requirement**
- **`success` Payload & Non-Idempotency Note** (whether repeating the payload fails after first run)
- **Full Error List**: Every `(EnumSymbol, NumericCode, Description, HttpStatus)` mapped to `error_<enum_name>_<expected_status>`
- **Contextual Stress List**: Every `stress_<scenario>_<expected_status>`

### Step 3: Upsert Workspace, `LOCAL` Environment & Resolve Collection via Postman MCP
1. Call `getWorkspaces`; if `<ProjectName>` does not exist, call `createWorkspace`.
2. Call `getEnvironments` in that workspace and filter strictly for `name == "LOCAL"` (never call `getEnvironment` on any other environment); if `LOCAL` does not exist, call `createEnvironment` with the reusable variables; if `LOCAL` already exists, call `getEnvironment` on `LOCAL` only and non-destructively merge only missing reusable variables via `putEnvironment` / `updateEnvironment` (preserving all existing values).
3. Call `getCollections` (and `getCollection` if found) inside that workspace, and resolve whether the collection is `<ProjectName>` (containing the `<module>` root folder) or an existing `<module>` collection (matched case-insensitively).

### Step 4: Validate URLs, Upsert Autonomously & Run Read-Only Post-Upsert Audit (No Confirmation Gates, No Execution)
1. **Pre-Upsert URL Completeness Gate (Mandatory Before Any Write)**:
   - Before invoking `createCollection`, `putCollection`, `createCollectionRequest`, or `updateCollectionRequest`, inspect the full outgoing payload in memory and assert that **100% of requests** (`success`, every `error_*`, every `stress_*`, plus all unrelated existing requests preserved from `getCollection`) have a valid, non-empty URL matching Section 5.4:
     - **Collection v2.1.0 path**: every leaf request item has `request.method` non-empty AND `request.url` defined with a non-empty `request.url.raw` plus synchronized `host`, `port`, `path` (and `query`/`variable` when applicable).
     - **Granular fallback path**: inspect the active MCP tool schema first and verify every call passes a non-empty top-level `url` string (plus `method`, `folder`/`folderId`, `headerData`/`headers`, `queryParams`, `dataMode`/`rawModeData`) — never an incompatible nested `request: { ... }` wrapper.
   - If any request fails this check, fix it in memory before calling any Postman write tool.
2. **Preferred — Single Atomic Non-Destructive Collection v2.1.0 Upsert**:
   - Build the path as a recursive chain of single-segment folder nodes (`<module>` -> route segments -> `<action_name>` -> `success` + `testes`) where no folder `name` ever contains `/`.
   - If the collection is new, build the complete nested Collection v2.1.0 JSON `item` tree in memory (every `success`, `error_*`, and `stress_*` carrying full `request.url` per Section 5.4.1) and persist it in **one** `createCollection` call.
   - If the collection already exists and `getCollection` returned the full tree, walk the existing `item` tree segment by segment: at each level, search for an existing folder matching `existing.name.replace(/\/+$/, "").toLowerCase() === segment.toLowerCase()` and reuse it if found (otherwise append `{ "name": segment, "item": [] }`). Place `success` (using `{{host_<module>}}:{{host_port_<module>}}`, `{{bearer_token_<module>}}` if protected, `{{default_page}}`/`{{default_page_size}}` if paginated, full `request.url`, literal endpoint-specific params/body, `cURL`, and non-idempotency note if applicable) and `testes` (reusing existing `testes` / `test` case-insensitively, containing every `error_<enum_name>_<expected_status>` and `stress_<scenario>_<expected_status>`, each with its own full `request.url`) inside `<action_name>` — preserving every unrelated existing folder, request, and existing `request.url` verbatim — and persist in **one** `putCollection` call.
3. **Fallback — Autonomous Granular Upsert** (only when `putCollection` is unavailable, rejects nested folders, or `getCollection` is truncated due to collection size):
   - Walk the segment array one segment at a time: check existing child folders case-insensitively (ignoring trailing `/`), and call `createCollectionFolder` **one single-segment folder per call** chained onto the resolved parent folder ID (never pass a slash-joined path as a folder `name`).
   - Create or update **`success`**, every **`error_<enum_name>_<expected_status>`**, and every **`stress_<scenario>_<expected_status>`** inside `<action_name>` and its `testes` subfolder via `createCollectionRequest` / `updateCollectionRequest` using the flat schema verified against the active MCP tool definition (Section 5.4.2, with explicit non-empty top-level `url` on every call), continuously in one pass with **zero** user confirmation or review prompts between items.
4. **Post-Upsert Read-Only URL Audit & Immediate Auto-Repair (Creation-Only, Zero Execution)**:
   - Immediately after persisting, run a **read-only inspection** via `getCollection` (or `getCollectionRequest` for each created/updated request — strictly metadata reads via Postman MCP, **never** executing HTTP calls) targeting the updated `<action_name>` folder and its `testes` subfolder.
   - Verify that **100% of persisted requests** (`success`, every `error_*`, and every `stress_*`) have a non-empty URL (`request.url.raw` non-empty in `getCollection`, or `url` non-empty in `getCollectionRequest`).
   - If **any** persisted request is missing a URL or has a null/empty `url` / `url.raw`, **immediately repair it** via `putCollection` or `updateCollectionRequest` (matching the exact tool schema) and re-run the read-only inspection until 100% of items report a valid non-empty URL.
5. **Stop immediately after the read-only URL audit passes** — do **not** run or validate any HTTP call.

### Step 5: Report Results
Return a concise summary containing:
- Workspace & Collection name (created or reused).
- **`LOCAL` Environment** status (created or updated) and reusable variables added or reused.
- Exact nested Postman folder chains created/updated using `->` notation (e.g., `core -> api -> public -> v1 -> User -> banks -> create_user_bank` and `core -> api -> public -> v1 -> User -> banks -> create_user_bank -> testes`).
- List of requests created/updated (`success`, every `error_*`, every `stress_*`) with expected HTTP status and non-idempotency caveats.
- **Read-Only Post-Upsert URL Audit Result**: explicit confirmation (e.g., `N/N requests verified with non-empty URLs across success and testes/ via read-only getCollection/getCollectionRequest inspection`, noting any item auto-repaired if applicable).
- Clear statement confirming **creation-only mode** (requests were not executed/validated against a live server).

---

## 7. Critical Safety Rules

1. **Creation-Only, Zero Execution**: Never run `curl`, HTTP clients, Collection Runner, Newman, or Postman MCP `run*` tools, and never start local servers to test endpoints.
2. **Never Read Secrets or `.env` Files**: Never read standard project `.env` files (`.env`, `.env.local`, `.env.development`, `.env.staging`, `.env.production`, `.env.*`, `mcp_secrets.env`), and never embed real JWTs, passwords, or API keys inside Postman environments, headers, payloads, or `cURL` examples.
3. **Strict `LOCAL`-Only Postman Environment & Variable Hygiene**: Read (`getEnvironment`) and update (`putEnvironment`/`updateEnvironment`) **exclusively** the Postman environment named `LOCAL` — **never** read, inspect, copy from, or modify `DEV`, `QA`, `HML`, `STAGING`, `PROD`, or any non-`LOCAL` environment. Always inspect `LOCAL` before updating, never overwrite developer-populated variables (such as `bearer_token_<module>`), and never create `LOCAL` variables for endpoint-specific values.
4. **Preserve Unrelated Postman Assets**: Never delete or overwrite unrelated workspaces, environments, collections, folders, or requests (or their existing `request.url` values) belonging to other endpoints.
5. **100% Error Enum Fidelity**: Never skip an error handled by the endpoint, and always derive `error_<enum_name>_<expected_status>` from the real Enum definition (not invented names).
6. **No Git Commits Inside `postman`**: Leave `changelog.md`, staging, commits, and pushes strictly to [git-admin.md](../../../agents/git-admin.md) / `git-*` skills.
7. **Autonomous Execution (Zero Confirmation Gates)**: Never ask the user for review, approval, or permission before creating or updating Postman workspaces, `LOCAL` environment variables, folders, `success` requests, or `/testes/` (`error_*` / `stress_*`) tests.
8. **Zero Slashes in Folder Names, Zero HTTP-Verb Folders & Case-Insensitive Deduplication**: Never create a Postman folder whose `name` contains `/` (e.g., `Core/api/...`), never create folders named `GET`/`POST`/`PUT`/`PATCH`/`DELETE`, always deduplicate sibling folders case-insensitively (ignoring trailing slashes), and always group sibling methods on the same route under distinct semantic `<action_name>` folders inside the same shared resource folder.
9. **Mandatory Non-Empty Request URLs & Read-Only Post-Upsert Audit (Zero Blank URLs)**: Every single request (`success`, every `error_*`, and every `stress_*`) **MUST** include a valid, non-empty URL matching the exact schema of the active MCP tool (`request.url` with mandatory non-empty `raw`, `host`, `port`, `path`, plus `query`/`variable` for Collection v2.1.0; or flat top-level `url` string for `createCollectionRequest` / `updateCollectionRequest`) — never relying on `cURL` inside `description` or implicit inheritance. Every sync **MUST** pass both pre-upsert URL validation and post-upsert read-only verification (`getCollection` / `getCollectionRequest`), immediately auto-repairing any blank URL before reporting.

---

## 8. Verification Checklist

- [ ] Target endpoint(s), Request/Response contracts, Validators, Service rules, and Error Enums inspected from diff/source.
- [ ] Workspace exists or was created matching project context (e.g., `Nievo-portal`).
- [ ] **`LOCAL`** environment exists or was created/merged non-destructively with reusable variables (`host_<module>`, `host_port_<module>`, `bearer_token_<module>`, `default_page`, `default_page_size`) and **zero** endpoint-specific variable pollution; **zero** non-`LOCAL` Postman environments (`DEV`, `QA`, `STAGING`, `PROD`, etc.) read or modified.
- [ ] True nested single-segment folder chain (`<module> -> <route segments> -> <action_name>`) verified: **zero** folder `name` values contain `/`, **zero** HTTP-verb folders (`GET`/`POST`/`PUT`/`PATCH`/`DELETE`) exist, sibling folders are deduplicated case-insensitively (ignoring trailing `/`), and multiple operations on the same route share the same resource folder under distinct semantic `<action_name>` subfolders.
- [ ] `success` request created/updated inside `<action_name>` using `{{...}}` `LOCAL` variables, explicit non-empty `url` (matching Section 5.4), literal endpoint-specific fields, complete `cURL`, and non-idempotency first-run note when applicable.
- [ ] `testes` subfolder (reusing existing `test` / `testes` case-insensitively) created inside `<action_name>` containing one `error_<enum_name>_<expected_status>` request per handled application error and contextual `stress_<scenario>_<expected_status>` requests — **100% of items** declaring their own explicit, non-empty `url` (never omitted, never inherited from `success`, never `cURL`-only).
- [ ] **Payload Schema & URL Audit Verified**: Pre-upsert check confirmed non-empty URLs on 100% of requests (Collection v2.1.0 `request.url.raw` + structured fields vs. granular flat top-level `url` + `headerData`/`queryParams`/`dataMode`/`rawModeData`), existing unrelated `request.url` values were preserved intact on merge, and post-upsert **read-only** audit (`getCollection` / `getCollectionRequest`) confirmed zero blank URLs (or auto-repaired and re-verified).
- [ ] Zero `.env` / `.env.*` / `mcp_secrets.env` reads and zero real secrets exposed.
- [ ] Sync executed fully autonomously with **zero** user review or confirmation prompts before creating Postman folders, `success`, or `/testes/` tests (preferring atomic `createCollection` / `putCollection` upserts).
- [ ] **Zero** HTTP requests, `curl` calls, or Postman Runner executions performed (creation-only verified).
