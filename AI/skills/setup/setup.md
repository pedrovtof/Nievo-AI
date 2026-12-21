---
name: setup
description: "Interactive project-scoped NIEVO onboarding for Linux and Windows: .gitignore guard, mcp_secrets_example.txt -> mcp_secrets.env, .agents/plugins/nievo/ (Docker MCP Gateway + stitch) and local MCP links (.mcp.json, .cursor/mcp.json), docker-mcp CLI, Nievo-AI submodule on develop, all 8 multi-AI directive files generated from a single template, and all relative hub-and-spoke symlinks."
---

# NIEVO Project & Multi-AI MCP Setup (`setup`)

## Hard Rules
1. **Strictly Project-Scoped**: All configs live inside the workspace (`.gitignore`, `mcp_secrets_example.txt`, `mcp_secrets.env`, `.agents/plugins/[[plugin-name]]/`, `.mcp.json`, `.cursor/mcp.json`, multi-AI directive files, `AI/`, `.agents/`, and multi-AI virtual directories). Never create/edit global MCP or home-dir secret files.
2. **Always Configure ALL Multi-AI Directives & Virtual Links (Mandatory)**: Always scaffold and verify **ALL 8** multi-AI directive files (`GEMINI.md`, `CLAUDE.md`, `AGENTS.md`, `DEEPSEEK.md`, `.github/copilot-instructions.md`, `.cursor/rules/nievo-rules.mdc`, `.windsurf/rules/nievo-rules.md`, `.clinerules/nievo-rules.md`), **ALL 15** hub-and-spoke virtual symlinks (`.gemini/`, `.claude/`, `.codex/`, `.opencode/`, `.roo/`, `.cline/`, `.github/`, `.cursor/`, `.windsurf/` -> `../.agents/*`), and local MCP links (`.mcp.json`, `.cursor/mcp.json`), **even if the developer does not currently use all of these AIs**, on both Linux/macOS and Windows, while preserving any pre-existing custom project rules.
3. **`.gitignore` Guard First**: Ensure `mcp_secrets.env`, `.agents/plugins/[[plugin-name]]/mcp_config.json`, `.mcp.json`, and `.cursor/mcp.json` match `git check-ignore -v` **before** creating `mcp_secrets.env` or `mcp_config.json`.
4. **Never Read Secrets**: Never read/print `.env*` or `mcp_secrets.env`, and never commit real keys. Inspect only `mcp_secrets_example.txt` / `templates/`.
5. **Catalog + `--servers` + `--secrets` (Never `--profile` + `--secrets`)**: In `docker-mcp v0.44.3+`, `--profile` is mutually exclusive with `--secrets`, `--catalog`, and `--servers`. Always use `--catalog https://desktop.docker.com/mcp/catalog/v3/catalog.yaml --servers [[list]] --secrets "[[PROJECT_ROOT]]/mcp_secrets.env"`. Default `--servers` (`brave,github-official,postman,gemini-api-docs,docker-docs,javadocs,terraform`) already includes `github-official`.
6. **Confirm Before Mutating & Preserve Existing Files**: Inspect read-only first, get user confirmation, never overwrite existing `mcp_secrets.env`, pre-existing custom rules in any directive file (`GEMINI.md`, `CLAUDE.md`, `AGENTS.md`, `DEEPSEEK.md`, IDE rules), or unrelated `mcp_config.json` entries.
7. **Submodule Always on `develop`**: Host projects must pin `Nievo-AI` to branch `develop` (`.gitmodules` `branch = develop` + local `develop` checkout). Check `git -C Nievo-AI status --short` first so uncommitted changes are never lost.
8. **Host vs. Self-Repo Mode**: In `Nievo-AI` itself, run Tasks 1, 2, and 4 only if requested, and skip consumer `Nievo-AI/...` submodule/symlink bootstrapping (verify internal `.agents/`, all 15 hub-and-spoke multi-AI symlinks, and all 8 directive files instead).
9. **No Git Commits**: Leave staging, `changelog.md`, commits, and pushes to `git-admin` / `git-*` skills.

---

## Execution Protocol

### Phase 1: Read-Only Pre-Flight Inspection
Detect OS (`uname -s` / `$env:OS`, arch), repo root (`git rev-parse --show-toplevel`), remote (`git remote get-url origin`), existing files/links (`Nievo-AI`, `AI`, `.gitignore`, `mcp_secrets_example.txt`, `mcp_secrets.env`, `.mcp.json`, `.cursor/mcp.json`, `.agents/`, all 8 multi-AI directive files, and `.gemini/`, `.claude/`, `.codex/`, `.opencode/`, `.roo/`, `.cline/`, `.github/`, `.cursor/`, `.windsurf/`), submodule branch (`git config -f .gitmodules --get submodule.Nievo-AI.branch` and `git -C Nievo-AI branch --show-current`), and Docker (`docker --version`, `docker info`, `docker mcp version`).

### Phase 2: Confirmation Gate
Summarize findings and confirm before editing:
1. Plugin dir `.agents/plugins/[[plugin-name]]/` (default `nievo`).
2. `.gitignore` guard (`mcp_secrets.env`, `.agents/plugins/[[plugin-name]]/mcp_config.json`, `.mcp.json`, `.cursor/mcp.json`) + `mcp_secrets_example.txt` -> `mcp_secrets.env`.
3. `mcp_config.json` (`nievo_ai` via `--catalog` + `--servers` + project `--secrets`, optional extra servers/`--config`, plus `stitch` HTTP server) and local multi-AI MCP symlinks (`.mcp.json`, `.cursor/mcp.json`).
4. Installing `docker-mcp` CLI plugin (if missing).
5. Host onboarding (if host project): `Nievo-AI` submodule on `develop`, **all 8** multi-AI directive files, `.agents/` hub links, and **all 15** multi-AI hub-and-spoke virtual symlinks.

### Phase 3 (Task 1 — Always First): `.gitignore`, Secrets Mold, Plugin Config & Local MCP Links
1. **`.gitignore`**: Idempotently append `mcp_secrets.env`, `.agents/plugins/[[plugin-name]]/mcp_config.json`, `.mcp.json`, and `.cursor/mcp.json`, then verify `git check-ignore -v mcp_secrets.env .agents/plugins/[[plugin-name]]/mcp_config.json .mcp.json .cursor/mcp.json` exits 0 before continuing.
2. **Secrets Mold**: Copy [templates/mcp_secrets_example.txt](./templates/mcp_secrets_example.txt) (or `Nievo-AI/AI/skills/setup/templates/mcp_secrets_example.txt`) to `./mcp_secrets_example.txt`. If `./mcp_secrets.env` does not exist, copy `mcp_secrets_example.txt` to `mcp_secrets.env` (`chmod 600 mcp_secrets.env` on Linux). Never read/overwrite an existing `mcp_secrets.env`.
3. **Plugin Files** in `.agents/plugins/[[plugin-name]]/`:
   - `plugin.json`: from [templates/plugin.json](./templates/plugin.json) (update `"name"` if custom).
   - `mcp_config.example.json`: from [templates/mcp_config.example.json](./templates/mcp_config.example.json) (versioned template keeping `[[PROJECT_ROOT]]/mcp_secrets.env` and `[[SUA_CHAVE_API_STITCH]]` placeholders).
   - `mcp_config.json`: copy from `mcp_config.example.json` replacing `[[PROJECT_ROOT]]` with the workspace absolute path (`C:/...` or `C:\\...` on Windows). If `mcp_config.json` exists, merge non-destructively preserving unrelated `mcpServers` keys and any existing non-placeholder `X-Goog-Api-Key`.
   - Optional catalog servers (`kubernetes`, `kubectl-mcp-server`, `prometheus`, `sonarqube`, `dockerhub`, `clickhouse`, `redis`, `mcp-discord`, `mcp-reddit`, `openapi-schema`): append to `--servers`; if any needs local non-secret settings (e.g., `prometheus_url`, `kubeconfig`), create `mcp_servers_config.yaml` and add `"--config", "[[PROJECT_ROOT]]/.agents/plugins/[[plugin-name]]/mcp_servers_config.yaml"`.
4. **Local Multi-AI MCP Symlinks (Host Projects — Claude Code & Cursor)**:
   - **Linux/macOS**:
     ```bash
     ln -sf .agents/plugins/[[plugin-name]]/mcp_config.json .mcp.json
     mkdir -p .cursor
     ln -sf ../.agents/plugins/[[plugin-name]]/mcp_config.json .cursor/mcp.json
     ```
   - **Windows (PowerShell — Admin or Developer Mode)**:
     ```powershell
     New-Item -ItemType SymbolicLink -Force -Path ".mcp.json" -Target ".agents\plugins\[[plugin-name]]\mcp_config.json"
     New-Item -ItemType Directory -Force -Path ".cursor" | Out-Null
     New-Item -ItemType SymbolicLink -Force -Path ".cursor\mcp.json" -Target "..\.agents\plugins\[[plugin-name]]\mcp_config.json"
     ```

### Phase 4 (Task 2): `docker-mcp` CLI Plugin (If `docker mcp version` Fails)
Release source: `https://github.com/docker/mcp-gateway/releases/download/v0.44.3/`
- **Linux (`amd64` / `arm64`)**: Download `docker-mcp-linux-[[arch]].tar.gz`, extract to `~/.docker/cli-plugins/`, `chmod +x ~/.docker/cli-plugins/docker-mcp`, run `docker mcp version`.
- **Windows**: Enable **MCP Toolkit** in Docker Desktop Settings, OR extract `docker-mcp-windows-[[arch]].tar.gz` into `"$env:USERPROFILE\.docker\cli-plugins"` and run `docker mcp version`.
*(Note: `docker.io/pedrovotf/nievo_ai:latest` is a Docker Desktop/`docker pass` profile and cannot be combined with `--secrets` in v0.44.3+.)* If Docker daemon is down, continue file setup and provide the commands to run later.

### Phase 5 (Task 3 — Host Projects Only): Submodule `develop`, All 8 Multi-AI Directives & All Relative Symlinks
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
2. **All 8 Multi-AI Directive Files via Single-Template Generator (Mandatory — Always Configure All 8)**: If any existing directive file already contains custom project-specific rules without `<!-- CUSTOM_PROJECT_RULES -->`, place those custom rules below a `<!-- CUSTOM_PROJECT_RULES -->` marker at the bottom of that file first, then generate/synchronize all 8 files from [templates/directive.template.md](./templates/directive.template.md) via [scripts/generate_directives.py](./scripts/generate_directives.py) (`python3 Nievo-AI/AI/skills/setup/scripts/generate_directives.py` in consumer projects, or `python3 AI/skills/setup/scripts/generate_directives.py` in `Nievo-AI` itself; auto-detects `consumer` vs. `self` manifest paths and preserves everything below `<!-- CUSTOM_PROJECT_RULES -->`):
   - `GEMINI.md` (Gemini / Antigravity: `@[AI/Start-here.md](AI/Start-here.md)`, `@[AI/Default.md](AI/Default.md)`, `@[AI/Rules.md](AI/Rules.md)`)
   - `CLAUDE.md` (Anthropic Claude Code: `@AI/Start-here.md`, `@AI/Default.md`, `@AI/Rules.md`)
   - `AGENTS.md` (Universal standard: OpenAI Codex CLI, DeepSeek via OpenCode/Cline/Roo Code, Cursor, Copilot, Windsurf, Gemini)
   - `DEEPSEEK.md` (DeepSeek CLI/agents)
   - `.github/copilot-instructions.md` (GitHub Copilot / VS Code)
   - `.cursor/rules/nievo-rules.mdc` (Cursor: YAML frontmatter `description:` + `alwaysApply: true`)
   - `.windsurf/rules/nievo-rules.md` (Windsurf: YAML frontmatter `trigger: always_on`)
   - `.clinerules/nievo-rules.md` (Cline / DeepSeek IDE: pure Markdown without frontmatter)
3. **Portable Relative Symlinks — `.agents/` Hub + ALL 15 Multi-AI Virtual Links (Always Use `ln -sfn` on Linux/macOS)**:
   - **Linux/macOS**:
     ```bash
     ln -sfn Nievo-AI/AI AI
     mkdir -p .agents/skills .agents/agents .gemini .claude .codex .opencode .roo .cline .github .cursor .windsurf
     for s in Nievo-AI/.agents/skills/*; do [ -d "$s" ] && ln -sfn "../../$s" ".agents/skills/$(basename "$s")"; done
     for a in Nievo-AI/.agents/agents/*.md; do [ -e "$a" ] && ln -sf "../../$a" ".agents/agents/$(basename "$a")"; done
     for d in .gemini .claude .codex .opencode .github .cursor; do
       ln -sfn ../.agents/skills "$d/skills"
       ln -sfn ../.agents/agents "$d/agents"
     done
     for d in .roo .cline .windsurf; do
       ln -sfn ../.agents/skills "$d/skills"
     done
     ```
   - **Windows (PowerShell — Admin or Developer Mode)**:
     ```powershell
     New-Item -ItemType SymbolicLink -Force -Path "AI" -Target "Nievo-AI\AI"
     New-Item -ItemType Directory -Force -Path ".agents\skills",".agents\agents",".gemini",".claude",".codex",".opencode",".roo",".cline",".github",".cursor",".windsurf" | Out-Null
     Get-ChildItem -Directory -Path "Nievo-AI\.agents\skills" | ForEach-Object {
       New-Item -ItemType SymbolicLink -Force -Path ".agents\skills\$($_.Name)" -Target "..\..\Nievo-AI\.agents\skills\$($_.Name)"
     }
     Get-ChildItem -File -Filter "*.md" -Path "Nievo-AI\.agents\agents" | ForEach-Object {
       New-Item -ItemType SymbolicLink -Force -Path ".agents\agents\$($_.Name)" -Target "..\..\Nievo-AI\.agents\agents\$($_.Name)"
     }
     foreach ($d in @(".gemini",".claude",".codex",".opencode",".github",".cursor")) {
       New-Item -ItemType SymbolicLink -Force -Path "$d\skills" -Target "..\.agents\skills"
       New-Item -ItemType SymbolicLink -Force -Path "$d\agents" -Target "..\.agents\agents"
     }
     foreach ($d in @(".roo",".cline",".windsurf")) {
       New-Item -ItemType SymbolicLink -Force -Path "$d\skills" -Target "..\.agents\skills"
     }
     ```
     *(In CMD, use equivalent `mklink /D` for directory links and `mklink` for file links.)*

### Phase 6 (Task 4): Verification & Handoff
1. Verify `git check-ignore -v mcp_secrets.env .agents/plugins/[[plugin-name]]/mcp_config.json .mcp.json .cursor/mcp.json`.
2. Validate JSON syntax of `plugin.json`, `mcp_config.example.json`, `mcp_config.json`, and verify `.mcp.json` / `.cursor/mcp.json` resolve to `mcp_config.json` (`python3 -m json.tool` or `ConvertFrom-Json`).
3. Verify zero broken symlinks across the entire workspace (`find . -path ./.git -prune -o -type l ! -exec test -e {} \; -print` / PowerShell `Get-ChildItem`), verify sample multi-AI resolution (`.claude/skills/setup/SKILL.md`, `.codex/skills/git-branch/SKILL.md`, `.opencode/agents/git-admin.md`), and run `python3 Nievo-AI/AI/skills/setup/scripts/generate_directives.py --check` (or `python3 AI/skills/setup/scripts/generate_directives.py --check` in `Nievo-AI`) to confirm zero drift across all 8 directive files (`GEMINI.md`, `CLAUDE.md`, `AGENTS.md`, `DEEPSEEK.md`, `.github/copilot-instructions.md`, `.cursor/rules/nievo-rules.mdc`, `.windsurf/rules/nievo-rules.md`, `.clinerules/nievo-rules.md`).
4. Host project: verify `git config -f .gitmodules --get submodule.Nievo-AI.branch` == `develop` and `git -C Nievo-AI branch --show-current` == `develop`.
5. If Docker is running, validate `docker mcp gateway run --catalog https://desktop.docker.com/mcp/catalog/v3/catalog.yaml --servers [[servers]] --secrets "$PWD/mcp_secrets.env" --dry-run`.
6. Instruct the developer to fill tokens manually in `mcp_secrets.env` and `X-Goog-Api-Key` in `mcp_config.json`, then reload their AI IDE/CLI (`Antigravity`, `Claude Code`, `Codex`, `Cursor`, `Windsurf`, `Copilot`, `OpenCode`, `Cline`, `Roo Code`).
7. **Claude Code `.claude/agents/` `tools:` Note**: Inform the developer that `AI/agents/*.md` intentionally preserve Antigravity's `tools:` frontmatter field; because Claude Code treats `tools:` as a strict tool-name *whitelist* (e.g., Antigravity `read_file`/`run_command` vs. Claude Code `Read`/`Bash`), `CLAUDE.md` and `.claude/skills/` work seamlessly out of the box, while invoking `.claude/agents/*.md` as Claude Code subagents may restrict tools unless adapted to Claude Code tool names.

---

## Quick Troubleshooting
- `cannot use --profile with ... --secrets`: Remove `--profile`; use `--catalog ... --servers ... --secrets "[[PROJECT_ROOT]]/mcp_secrets.env"`.
- `Reading catalog from [docker-mcp.yaml]` / `0 tools listed`: Missing `--catalog https://desktop.docker.com/mcp/catalog/v3/catalog.yaml`.
- `docker: unknown command: docker mcp`: Install `docker-mcp` binary into `~/.docker/cli-plugins` (or `%USERPROFILE%\.docker\cli-plugins`).
- `Can't start [[server]]: failed to connect`: Remove optional server from `--servers` or configure `--config .../mcp_servers_config.yaml`.
- `Claude Code subagent reports missing tool`: Expected when using Antigravity `tools:` names via `.claude/agents/`; rely on `CLAUDE.md` + `.claude/skills/` directly or map tool names if overriding an agent locally.
