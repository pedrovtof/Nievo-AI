---
name: setup
description: Interactive project-scoped NIEVO onboarding for Linux and Windows: .gitignore guard, mcp_secrets_example.txt -> mcp_secrets.env, .agents/plugins/nievo/ (Docker MCP Gateway catalog + servers + secrets and stitch), docker-mcp CLI setup, Nievo-AI submodule on develop, GEMINI.md, and relative symlinks.
---

# NIEVO Project & MCP Setup (`setup`)

## Hard Rules
1. **Strictly Project-Scoped**: All configs live inside the workspace (`.gitignore`, `mcp_secrets_example.txt`, `mcp_secrets.env`, `.agents/plugins/<plugin-name>/`, `GEMINI.md`, `AI/`, `.agents/skills/`, `.agents/agents/`). Never create/edit global MCP or home-dir secret files.
2. **`.gitignore` Guard First**: Ensure `mcp_secrets.env` and `.agents/plugins/<plugin-name>/mcp_config.json` match `git check-ignore -v` **before** creating `mcp_secrets.env`.
3. **Never Read Secrets**: Never read/print `.env*` or `mcp_secrets.env`, and never commit real keys. Inspect only `mcp_secrets_example.txt` / `templates/`.
4. **Catalog + `--servers` + `--secrets` (Never `--profile` + `--secrets`)**: In `docker-mcp v0.44.3+`, `--profile` is mutually exclusive with `--secrets`, `--catalog`, and `--servers`. Always use `--catalog https://desktop.docker.com/mcp/catalog/v3/catalog.yaml --servers <list> --secrets "<PROJECT_ROOT>/mcp_secrets.env"`. Default `--servers` (`brave,github-official,postman,gemini-api-docs,docker-docs,javadocs,terraform`) already includes `github-official`.
5. **Confirm Before Mutating & Preserve Existing Files**: Inspect read-only first, get user confirmation, never overwrite existing `mcp_secrets.env`, custom `GEMINI.md` rules, or unrelated `mcp_config.json` entries.
6. **Submodule Always on `develop`**: Host projects must pin `Nievo-AI` to branch `develop` (`.gitmodules` `branch = develop` + local `develop` checkout). Check `git -C Nievo-AI status --short` first so uncommitted changes are never lost.
7. **Host vs. Self-Repo Mode**: In `Nievo-AI` itself, run Tasks 1, 2, and 4 only if requested, and skip consumer `Nievo-AI/...` submodule/symlink bootstrapping (verify internal `.agents/skills/*/SKILL.md` and `.agents/agents/*.md` instead).
8. **No Git Commits**: Leave staging, `changelog.md`, commits, and pushes to `git-admin` / `git-*` skills.

---

## Execution Protocol

### Phase 1: Read-Only Pre-Flight Inspection
Detect OS (`uname -s` / `$env:OS`, arch), repo root (`git rev-parse --show-toplevel`), remote (`git remote get-url origin`), existing files/links (`Nievo-AI`, `AI`, `GEMINI.md`, `.gitignore`, `mcp_secrets_example.txt`, `mcp_secrets.env`, `.agents/`), submodule branch (`git config -f .gitmodules --get submodule.Nievo-AI.branch` and `git -C Nievo-AI branch --show-current`), and Docker (`docker --version`, `docker info`, `docker mcp version`).

### Phase 2: Confirmation Gate
Summarize findings and confirm before editing:
1. Plugin dir `.agents/plugins/<plugin-name>/` (default `nievo`).
2. `.gitignore` guard + `mcp_secrets_example.txt` -> `mcp_secrets.env`.
3. `mcp_config.json` (`nievo_ai` via `--catalog` + `--servers` + project `--secrets`, optional extra servers/`--config`, plus `stitch` HTTP server).
4. Installing `docker-mcp` CLI plugin (if missing).
5. Host onboarding (if host project): `Nievo-AI` submodule on `develop`, `GEMINI.md`, relative symlinks.

### Phase 3 (Task 1 — Always First): `.gitignore`, Secrets Mold & Plugin Config
1. **`.gitignore`**: Idempotently append `mcp_secrets.env` and `.agents/plugins/<plugin-name>/mcp_config.json`, then verify `git check-ignore -v mcp_secrets.env .agents/plugins/<plugin-name>/mcp_config.json` exits 0 before continuing.
2. **Secrets Mold**: Copy [templates/mcp_secrets_example.txt](./templates/mcp_secrets_example.txt) (or `Nievo-AI/AI/GEMINI/skills/setup/templates/mcp_secrets_example.txt`) to `./mcp_secrets_example.txt`. If `./mcp_secrets.env` does not exist, copy `mcp_secrets_example.txt` to `mcp_secrets.env` (`chmod 600 mcp_secrets.env` on Linux). Never read/overwrite an existing `mcp_secrets.env`.
3. **Plugin Files** in `.agents/plugins/<plugin-name>/`:
   - `plugin.json`: from [templates/plugin.json](./templates/plugin.json) (update `"name"` if custom).
   - `mcp_config.example.json`: from [templates/mcp_config.example.json](./templates/mcp_config.example.json) (versioned template keeping `<PROJECT_ROOT>/mcp_secrets.env` and `<SUA_CHAVE_API_STITCH>` placeholders).
   - `mcp_config.json`: copy from `mcp_config.example.json` replacing `<PROJECT_ROOT>` with the workspace absolute path (`C:/...` or `C:\\...` on Windows). If `mcp_config.json` exists, merge non-destructively preserving unrelated `mcpServers` keys and any existing non-placeholder `X-Goog-Api-Key`.
   - Optional catalog servers (`kubernetes`, `kubectl-mcp-server`, `prometheus`, `sonarqube`, `dockerhub`, `clickhouse`, `redis`, `mcp-discord`, `mcp-reddit`, `openapi-schema`): append to `--servers`; if any needs local non-secret settings (e.g., `prometheus_url`, `kubeconfig`), create `mcp_servers_config.yaml` and add `"--config", "<PROJECT_ROOT>/.agents/plugins/<plugin-name>/mcp_servers_config.yaml"`.

### Phase 4 (Task 2): `docker-mcp` CLI Plugin (If `docker mcp version` Fails)
Release source: `https://github.com/docker/mcp-gateway/releases/download/v0.44.3/`
- **Linux (`amd64` / `arm64`)**: Download `docker-mcp-linux-<arch>.tar.gz`, extract to `~/.docker/cli-plugins/`, `chmod +x ~/.docker/cli-plugins/docker-mcp`, run `docker mcp version`.
- **Windows**: Enable **MCP Toolkit** in Docker Desktop Settings, OR extract `docker-mcp-windows-<arch>.tar.gz` into `"$env:USERPROFILE\.docker\cli-plugins"` and run `docker mcp version`.
*(Note: `docker.io/pedrovotf/nievo_ai:latest` is a Docker Desktop/`docker pass` profile and cannot be combined with `--secrets` in v0.44.3+.)* If Docker daemon is down, continue file setup and provide the commands to run later.

### Phase 5 (Task 3 — Host Projects Only): Submodule `develop`, `GEMINI.md` & Relative Symlinks
1. **Submodule `Nievo-AI` (`develop`)**:
   - Missing: `git submodule add -b develop https://github.com/pedrovtof/Nievo-Skills.git ./Nievo-AI/ && git submodule update --init --recursive && git -C Nievo-AI checkout develop`
   - Existing (check `git -C Nievo-AI status --short` first; warn & stop if dirty):
     ```bash
     git submodule set-branch --branch develop Nievo-AI
     git submodule sync -- Nievo-AI
     git submodule update --init --recursive
     git -C Nievo-AI fetch origin develop
     git -C Nievo-AI checkout develop || git -C Nievo-AI checkout -b develop origin/develop
     git -C Nievo-AI pull --ff-only origin develop
     ```
2. **`GEMINI.md`**: Create from the canonical directive template in [README.md](../../../../README.md#L57-L82) if absent; if present, ensure `` `@[AI/Start-here.md](AI/Start-here.md)` ``, `` `@[AI/Default.md](AI/Default.md)` ``, and `` `@[AI/Rules.md](AI/Rules.md)` `` are included without removing project rules.
3. **Portable Relative Symlinks** (always use `ln -sfn` for directory symlinks on Linux/macOS to avoid nested link pitfalls):
   - **Linux/macOS**:
     ```bash
     ln -sfn Nievo-AI/AI AI
     mkdir -p .agents/skills .agents/agents
     for s in Nievo-AI/.agents/skills/*; do [ -d "$s" ] && ln -sfn "../../$s" ".agents/skills/$(basename "$s")"; done
     for a in Nievo-AI/.agents/agents/*.md; do [ -e "$a" ] && ln -sf "../../$a" ".agents/agents/$(basename "$a")"; done
     ```
   - **Windows (PowerShell — Admin or Developer Mode)**: Same relative targets (`Nievo-AI\AI` for `AI`, `..\..\Nievo-AI\.agents\skills\<name>`, `..\..\Nievo-AI\.agents\agents\<name>.md`) via `New-Item -ItemType SymbolicLink -Force` (or `mklink /D` / `mklink` in CMD).

### Phase 6 (Task 4): Verification & Handoff
1. Verify `git check-ignore -v mcp_secrets.env .agents/plugins/<plugin-name>/mcp_config.json`.
2. Validate JSON syntax of `plugin.json`, `mcp_config.example.json`, `mcp_config.json` (`python3 -m json.tool` or `ConvertFrom-Json`).
3. Verify zero broken symlinks (`find .agents -type l ! -exec test -e {} \; -print` / PowerShell `Get-ChildItem`).
4. Host project: verify `GEMINI.md` references, `git config -f .gitmodules --get submodule.Nievo-AI.branch` == `develop`, and `git -C Nievo-AI branch --show-current` == `develop`.
5. If Docker is running, validate `docker mcp gateway run --catalog https://desktop.docker.com/mcp/catalog/v3/catalog.yaml --servers <servers> --secrets "$PWD/mcp_secrets.env" --dry-run`.
6. Instruct the developer to fill tokens manually in `mcp_secrets.env` and `X-Goog-Api-Key` in `mcp_config.json`, then reload Antigravity (`Additional Options (...) > MCP Servers`).

---

## Quick Troubleshooting
- `cannot use --profile with ... --secrets`: Remove `--profile`; use `--catalog ... --servers ... --secrets "<PROJECT_ROOT>/mcp_secrets.env"`.
- `Reading catalog from [docker-mcp.yaml]` / `0 tools listed`: Missing `--catalog https://desktop.docker.com/mcp/catalog/v3/catalog.yaml`.
- `docker: unknown command: docker mcp`: Install `docker-mcp` binary into `~/.docker/cli-plugins` (or `%USERPROFILE%\.docker\cli-plugins`).
- `Can't start <server>: failed to connect`: Remove optional server from `--servers` or configure `--config .../mcp_servers_config.yaml`.
