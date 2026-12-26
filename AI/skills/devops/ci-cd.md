---
name: ci-cd
description: "Interactive GitHub Actions CI/CD test workflow generator: asks the user whether to create a test workflow, gathers entity/stack context (Docker, .NET, Python, Node/JS, or custom), validates that no matching workflow already exists in .github/workflows/ before creating, and scaffolds a least-privilege workflow."
---

# GitHub Actions CI/CD Test Workflow (`ci-cd`)

## Hard Rules

1. **Mandatory Ask-First Gate**: Always ask the user whether to create a GitHub Actions test workflow before writing any file. If declined, stop cleanly with zero mutations.
2. **Context-Driven Discovery**: Inspect non-secret root hints (`*.sln`, `*.csproj`, `pyproject.toml`, `requirements.txt`, `package.json`, `DockerFile`/`Dockerfile`, `docker-bake.hcl`, `makefile`) to propose defaults, and confirm missing context before scaffolding.
3. **Pre-Creation Existence & Overlap Validation**: Read-only inspect all `.github/workflows/*.{yml,yaml}` (`name:`, `on:`, `jobs:`). Verify zero case-insensitive `.yml`/`.yaml` filename collisions and zero existing test jobs covering the same `[[ENTITY_NAME]]` + stack. Never silently overwrite; on collision/overlap, report the matching file and job ID, then ask whether to **preserve**, **merge/update** (showing planned diff first), or **rename/rescope** and re-check.
4. **Least-Privilege & Zero `.env` Reads**: Never read, print, or edit `.env`, `.env.*`, or `mcp_secrets.env`. Never hardcode secrets; inject confirmed secret names only via job/step `env:` as `${{ secrets.[[SECRET_NAME]] }}` and never print them. Every workflow MUST set `permissions: { contents: read }` and `concurrency:` with `cancel-in-progress: true`.
5. **No Git Commits or Pipeline Runs**: Scope is strictly `.github/workflows/` YAML scaffolding and local validation; leave commits/PRs to `git-admin` and never trigger remote runs.

---

## Execution Protocol

1. **Pre-Flight & Interactive Gate** (Hard Rules 1–3):
   - Ask whether to create a test workflow (stop if no).
   - Confirm missing context: stack (`docker`, `dotnet`, `python`, `node`/`javascript`, or `custom`), `[[ENTITY_NAME]]` (slug `[[ENTITY_SLUG]]`), `[[WORKING_DIRECTORY]]` (default `.`), `[[RUNTIME_VERSION]]`, triggers (`pull_request` / `push` on `[[TARGET_BRANCHES]]`, optional `workflow_dispatch`), `[[TEST_COMMAND]]`, required secret/variable names (names only), and target filename `.github/workflows/test-[[ENTITY_SLUG]].yml`.
   - Run the Hard Rule 3 existence & overlap check before writing.

2. **Scaffold `.github/workflows/[[WORKFLOW_FILE]].yml`** (`mkdir -p .github/workflows`, pinned action versions):
   - **Base Workflow Skeleton**:
     ```yaml
     name: "Test [[ENTITY_NAME]]"
     on:
       pull_request: { branches: ["[[TARGET_BRANCH]]"] }
       push: { branches: ["[[TARGET_BRANCH]]"] }
     permissions: { contents: read }
     concurrency: { group: "${{ github.workflow }}-${{ github.ref }}", cancel-in-progress: true }
     jobs:
       test-[[STACK]]:
         runs-on: ubuntu-latest
         defaults: { run: { working-directory: "[[WORKING_DIRECTORY]]" } }
         steps:
           - name: Checkout repository
             uses: actions/checkout@v4
           # Append stack steps from the matrix below
     ```
     Add `paths:` filters scoped to `[[WORKING_DIRECTORY]]/**` and `.github/workflows/[[WORKFLOW_FILE]].yml` in multi-service repos; add `workflow_dispatch:` only if requested.
   - **Stack Steps Matrix** (append after `actions/checkout@v4`):
     | Stack | Setup Action | Build / Install Steps | Test Step |
     | :--- | :--- | :--- | :--- |
     | `dotnet` (`test-dotnet`) | `actions/setup-dotnet@v4` (`dotnet-version: "[[RUNTIME_VERSION]]"`) | `dotnet restore` -> `dotnet build --no-restore --configuration Release` | `dotnet test --no-build --configuration Release --verbosity normal` |
     | `python` (`test-python`) | `actions/setup-python@v5` (`python-version: "[[RUNTIME_VERSION]]"`) | `python -m pip install --upgrade pip && [[INSTALL_COMMAND]]` | `pytest` |
     | `docker` (`test-docker`) | `docker/setup-buildx-action@v3` | — | `docker build --file "[[DOCKERFILE_PATH]]" --tag "[[ENTITY_SLUG]]:test" .` (or `docker buildx bake --check` if `docker-bake.hcl` exists; never push) |
     | `node`/`javascript` (`test-node`) | `actions/setup-node@v4` (`node-version: "[[RUNTIME_VERSION]]"`, `cache: npm`, `cache-dependency-path: "[[WORKING_DIRECTORY]]/package-lock.json"`) | `npm ci` | `npm test` |
     | `custom` | User-confirmed setup steps | User-confirmed install/build steps | `[[TEST_COMMAND]]` |

3. **Verification**: Confirm target file exists without unintended overwrites, validate YAML read-only (`python3 -c "import yaml, sys; yaml.safe_load(open(sys.argv[1]))" .github/workflows/[[WORKFLOW_FILE]].yml` or structural check of `name`, `on`, `permissions`, `jobs`), verify `permissions: { contents: read }` and zero hardcoded secrets/`.env` reads, remind user to configure required secrets/variables in GitHub Settings, and report created/updated/preserved files with zero commits or remote runs.
