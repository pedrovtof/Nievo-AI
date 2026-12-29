# Nievo-Skills (Nievo-AI)

Generic global AI skills, directives, workflows, and rule orchestrations for **NIEVO** projects.

This repository is designed to be consumed as a Git submodule (`Nievo-AI`) across multiple projects, providing a single source of truth for AI agent directives, skills, and coding standards.

---

## 1. Submodule Integration

To include this repository in a new or existing NIEVO project:

> [!IMPORTANT]
> **Regra Obrigatória (`branch = develop`)**:
> Em todos os projetos consumidores, o submódulo `Nievo-AI` **DEVE** sempre apontar e rastrear exclusivamente a branch **`develop`** (`branch = develop` no `.gitmodules` e checkout local na branch `develop` — nunca `main` ou outra branch).

```bash
# Add submodule into ./Nievo-AI directory tracking branch develop (mandatory)
git submodule add -b develop https://github.com/pedrovtof/Nievo-Skills.git ./Nievo-AI/

# Initialize submodules and ensure Nievo-AI is on branch develop
git submodule update --init --recursive
git -C Nievo-AI checkout develop
```

> [!NOTE]
> When cloning an existing project that already includes `Nievo-AI`, initialize submodules and ensure the `develop` branch is active:
> ```bash
> git submodule update --init --recursive
> git -C Nievo-AI checkout develop
> ```

### Enforcing `develop` on an Existing Submodule

If `Nievo-AI` was previously added without `-b develop`, is on `main`, or is in `HEAD detached` state, enforce the `develop` branch tracking with:

```bash
git submodule set-branch --branch develop Nievo-AI
git submodule sync -- Nievo-AI
git -C Nievo-AI fetch origin develop
git -C Nievo-AI checkout develop || git -C Nievo-AI checkout -b develop origin/develop
git -C Nievo-AI pull --ff-only origin develop
```

### Updating the Submodule to the Latest `develop`

```bash
git -C Nievo-AI checkout develop && git -C Nievo-AI pull --ff-only origin develop
```

---

## 2. Multi-AI Project Directives Configuration (`GEMINI.md`, `CLAUDE.md`, `AGENTS.md`, `DEEPSEEK.md` & IDE Rules)

NIEVO-AI follows a **Single Source of Truth** architecture: all core rules live canonically in `AI/Start-here.md`, `AI/Default.md`, `AI/Rules.md`, `AI/skills/`, `AI/agents/`, and `manifest/`. Every provider-specific directive file is a concise derivative pointing to the same canonical source.

> [!NOTE]
> **Lean session start**: `AI/Start-here.md` loads only `AI/Default.md`, `AI/Rules.md`, and the `manifest/` routing files on every session. `README.md`, `changelog.md`, and `makefile` are read on demand, which avoids spending tokens on large reference files before any work starts.
>
> **Project design folder**: front-end design references live in a `Design/` folder at the root of each consumer project (optional). It is not inside `AI/`, because `AI/` is shared by every project through the Nievo-AI submodule symlink.

> [!IMPORTANT]
> **Regra Obrigatória Multi-IA (Sempre Configurar Todos os 8 Arquivos)**:
> Em todo projeto consumidor (e na skill `setup`), **TODOS os 8 arquivos de diretrizes abaixo DEVEM ser configurados em conjunto**, mesmo que o desenvolvedor utilize apenas uma IA no momento. Isso garante portabilidade imediata entre equipes que usam **Gemini / Antigravity**, **Anthropic Claude Code**, **OpenAI Codex CLI**, **DeepSeek (CLI / OpenCode / Roo Code / Cline)**, **GitHub Copilot**, **Cursor** e **Windsurf** — sempre preservando regras customizadas pré-existentes do projeto.

| Provider / IDE | Directive File | Native Loading Mechanism |
| :--- | :--- | :--- |
| **Google Gemini / Antigravity** | [GEMINI.md](GEMINI.md) | `@[AI/Start-here.md](AI/Start-here.md)`, `@[AI/Default.md](AI/Default.md)`, `@[AI/Rules.md](AI/Rules.md)` |
| **Anthropic Claude Code** | [CLAUDE.md](CLAUDE.md) | `@AI/Start-here.md`, `@AI/Default.md`, `@AI/Rules.md` |
| **OpenAI Codex / Universal Standard** | [AGENTS.md](AGENTS.md) | Mandatory read pointers to `AI/Start-here.md`, `AI/Default.md`, `AI/Rules.md`, `.agents/`, and `manifest/` |
| **DeepSeek CLI / OpenCode / Roo / Cline** | [DEEPSEEK.md](DEEPSEEK.md) | Mandatory read pointers to `AI/Start-here.md`, `AI/Default.md`, `AI/Rules.md`, `.opencode/`, `.roo/`, `.cline/`, `.agents/` |
| **GitHub Copilot / VS Code** | [.github/copilot-instructions.md](.github/copilot-instructions.md) | Repository-wide instructions pointing to `AI/...`, `.github/skills/`, `.github/agents/`, `.agents/`, `manifest/` |
| **Cursor** | [.cursor/rules/nievo-rules.mdc](.cursor/rules/nievo-rules.mdc) | YAML frontmatter (`description:` + `alwaysApply: true`) pointing to `AI/...`, `.cursor/skills/`, `.cursor/agents/`, `.agents/` |
| **Windsurf** | [.windsurf/rules/nievo-rules.md](.windsurf/rules/nievo-rules.md) | YAML frontmatter (`trigger: always_on`) pointing to `AI/...`, `.windsurf/skills/`, `.agents/` |
| **Cline / DeepSeek IDE** | [.clinerules/nievo-rules.md](.clinerules/nievo-rules.md) | Pure Markdown (no frontmatter) pointing to `AI/...`, `.cline/skills/`, `.agents/` |

### Single-Template Directive Generator (Zero Drift Across All 8 Files)

All 8 directive files are generated from a single canonical template ([AI/skills/setup/templates/directive.template.md](AI/skills/setup/templates/directive.template.md)) by [AI/skills/setup/scripts/generate_directives.py](AI/skills/setup/scripts/generate_directives.py) (standard-library Python 3, cross-platform):

- **Auto Mode (`--mode auto`, default)**: Detects `Nievo-AI/` at `--root` to emit `Nievo-AI/manifest/...` links in consumer projects or `manifest/...` inside `Nievo-AI` itself.
- **Drift Check (`--check`)**: Exits `0` when all 8 files match the canonical template and `1` if any file is missing or drifted.
- **Custom Project Rules Preservation**: Any project-specific rules placed below `<!-- CUSTOM_PROJECT_RULES -->` at the bottom of a directive file are preserved across regenerations and `--check` validations.

```bash
# Consumer project root (generates or updates all 8 directive files)
python3 Nievo-AI/AI/skills/setup/scripts/generate_directives.py

# Verify zero drift across all 8 directive files (consumer project or Nievo-AI itself)
python3 Nievo-AI/AI/skills/setup/scripts/generate_directives.py --check
```

```mermaid
classDiagram
    direction LR
    class DirectiveTarget {
        <<value_object>>
        +String relative_path
        +String title
        +String intro
        +String base_heading
        +String include_style
        +String rel_prefix
        +String lookup_dirs
        +String frontmatter
    }
    class generate_directives {
        <<service>>
        +resolve_mode(root: Path, mode: String) String
        +render_directive(template_text: String, target: DirectiveTarget, resolved_mode: String) String
        +merge_with_custom_tail(rendered_base: String, existing_text: String) String
        +sync_directives(root: Path, mode: String, check_only: Boolean, template_path: Path) List~String~
    }
    generate_directives "1" --> "8" DirectiveTarget : renders from directive.template.md
```

### Canonical Templates (Root Directives)

#### `GEMINI.md` (Gemini / Antigravity)
```markdown
# Diretrizes Obrigatórias do Projeto

Em toda inicialização e execução neste projeto, o agente DEVE seguir e considerar ativas as regras e instruções dos seguintes arquivos essenciais:

## Arquivos Base e Regras Globais

@[AI/Start-here.md](AI/Start-here.md)

@[AI/Default.md](AI/Default.md)

@[AI/Rules.md](AI/Rules.md)

---

## Instruções de Inicialização (Checklist Padrão)

Toda vez que interagir no projeto:

1. Respeitar o fluxo de [AI/Default.md](AI/Default.md):
   - Executar direto quando o pedido for claro; pedir contexto ou perguntar se o usuário quer opinião ou implementação somente quando o pedido for ambíguo.
   - Se a tarefa envolver design/front-end, consultar `Design/` na raiz do projeto (pasta própria de cada projeto, opcional).
2. Cumprir integralmente todas as exigências de [AI/Rules.md](AI/Rules.md) (Changelog, README, Documentação, Testes, Diagramas Mermaid/dbdiagram, sincronização Postman MCP somente-criação restrita exclusivamente à environment `LOCAL`, políticas de commit/branch e proibição absoluta de leitura de `.env` / `.env.*` / `mcp_secrets.env`).
3. Para procedimentos especializados (git, documentação, banco de dados, linguagens, setup), consultar as skills e agents correspondentes em `AI/skills/`, `AI/agents/`, `.agents/`, `.gemini/` e nos manifestos `Nievo-AI/manifest/agents/agents.yaml` e `Nievo-AI/manifest/skills/skills.yaml`.
```

#### `CLAUDE.md` (Anthropic Claude Code)
```markdown
# Diretrizes Obrigatórias do Projeto

Em toda inicialização e execução neste projeto, o agente DEVE seguir e considerar ativas as regras e instruções dos seguintes arquivos essenciais:

## Arquivos Base e Regras Globais

@AI/Start-here.md
@AI/Default.md
@AI/Rules.md

---

## Instruções de Inicialização (Checklist Padrão)

Toda vez que interagir no projeto:

1. Respeitar o fluxo de [AI/Default.md](AI/Default.md) (perguntar só quando o pedido for ambíguo; `Design/` do projeto para front-end).
2. Cumprir integralmente [AI/Rules.md](AI/Rules.md) (Changelog, README, Documentação, Testes, Diagramas Mermaid/dbdiagram, Postman MCP somente-criação restrito à environment `LOCAL`, políticas Git e proibição absoluta de leitura de `.env` / `.env.*` / `mcp_secrets.env`).
3. Consultar skills e agents em `AI/skills/`, `AI/agents/`, `.claude/skills/`, `.claude/agents/`, `.agents/` e nos manifestos `Nievo-AI/manifest/`.
```

#### `AGENTS.md` (Universal: OpenAI Codex CLI, DeepSeek, Cursor, Copilot, Windsurf, Gemini) & `DEEPSEEK.md`
Use the exact same structure as [AGENTS.md](AGENTS.md) and [DEEPSEEK.md](DEEPSEEK.md) in this repository (explicit mandatory read list for `AI/Start-here.md`, `AI/Default.md`, `AI/Rules.md`, plus pointers to `AI/skills/`, `AI/agents/`, `.agents/`, and `Nievo-AI/manifest/`). Likewise, copy or adapt [.github/copilot-instructions.md](.github/copilot-instructions.md), [.cursor/rules/nievo-rules.mdc](.cursor/rules/nievo-rules.mdc), [.windsurf/rules/nievo-rules.md](.windsurf/rules/nievo-rules.md), and [.clinerules/nievo-rules.md](.clinerules/nievo-rules.md) to the consumer project root (keeping relative links pointing to `AI/...` and `Nievo-AI/manifest/...`).

---

## 3. Symbolic Links Setup — Hub-and-Spoke Multi-AI Architecture (`.agents/`)

To make AI directives, skills, and custom agents discoverable across **all AI CLIs and IDEs** (Antigravity, Gemini CLI, Claude Code, OpenAI Codex CLI, DeepSeek via OpenCode / Roo Code / Cline, GitHub Copilot, Cursor, and Windsurf) without duplicating files, NIEVO-AI uses a **Hub-and-Spoke relative symbolic link topology**:

- **Canonical Source**: `AI/skills/` and `AI/agents/` (inside `Nievo-AI/AI/` in consumer projects).
- **Central Hub (`.agents/`)**: `.agents/skills/[[skill-name]]/SKILL.md` and `.agents/agents/[[agent-name]].md` aggregate shared submodule assets alongside any project-specific custom skills/agents.
- **Provider Spokes (15 Relative Virtual Links)**: Every AI provider folder points to the central `.agents/` hub via `../.agents/skills` and `../.agents/agents`.

### Why Hub-and-Spoke Relative Symbolic Links?
- **Directive Resolution**: Directives in `GEMINI.md`, `CLAUDE.md`, `AGENTS.md`, `DEEPSEEK.md`, and IDE rules reference `AI/...`. Creating an `AI` symlink pointing to `Nievo-AI/AI` resolves all references identically across providers.
- **Zero Duplication Across Providers**: Adding or updating a skill/agent inside `.agents/` automatically makes it visible in `.gemini/`, `.claude/`, `.codex/`, `.opencode/`, `.roo/`, `.cline/`, `.github/`, `.cursor/`, and `.windsurf/`.
- **Project Extensibility**: The host project maintains its own `.agents/skills/` and `.agents/agents/` directories, mixing shared submodule assets with project-specific skills/agents without conflicts.
- **Portability**: Relative targets (`../../Nievo-AI/.agents/...` and `../.agents/...`) resolve cleanly regardless of clone path, inside Docker containers, and across Linux, macOS, and Windows.

> [!IMPORTANT]
> **Sempre Configurar TODOS os Links Virtuais Multi-IA**:
> Todos os **15 links virtuais** do **Step 3.5** devem sempre ser configurados em conjunto (junto com os 8 arquivos da Seção 2), mesmo que o desenvolvedor utilize apenas uma IA no momento.

---

### Step 3.1: Link the `AI/` Directory

Create a symbolic link at the project root pointing to `Nievo-AI/AI`:

- **Linux / macOS (Bash)**:
  ```bash
  ln -s Nievo-AI/AI AI
  ```

- **Windows (PowerShell - run as Administrator or with Developer Mode)**:
  ```powershell
  New-Item -ItemType SymbolicLink -Path "AI" -Target "Nievo-AI\AI"
  ```

- **Windows (CMD)**:
  ```cmd
  mklink /D AI Nievo-AI\AI
  ```

---

### Step 3.2: Initialize the `.agents/skills/` Directory

Ensure the target directory exists in your host project:

- **Linux / macOS**:
  ```bash
  mkdir -p .agents/skills
  ```

- **Windows (PowerShell)**:
  ```powershell
  New-Item -ItemType Directory -Force -Path ".agents\skills"
  ```

---

### Step 3.3: Link Skills into `.agents/skills/`

Each skill directory must be linked individually into `.agents/skills/`.

#### Example: Linking `dbdiagram`
For example, to link the `dbdiagram` skill:

- **Linux / macOS (Bash)**:
  ```bash
  ln -s ../../Nievo-AI/.agents/skills/dbdiagram .agents/skills/dbdiagram
  ```

- **Windows (PowerShell)**:
  ```powershell
  New-Item -ItemType SymbolicLink -Path ".agents\skills\dbdiagram" -Target "..\..\Nievo-AI\.agents\skills\dbdiagram"
  ```

- **Windows (CMD)**:
  ```cmd
  mklink /D .agents\skills\dbdiagram ..\..\Nievo-AI\.agents\skills\dbdiagram
  ```

#### Batch Linking (All Existing Skills)
To link all skills present in `Nievo-AI/.agents/skills/` at once:

- **Linux / macOS (Bash)**:
  ```bash
  for skill in Nievo-AI/.agents/skills/*; do
    [ -d "$skill" ] && ln -sfn "../../$skill" ".agents/skills/$(basename "$skill")"
  done
  ```

- **Windows (PowerShell)**:
  ```powershell
  Get-ChildItem -Directory -Path "Nievo-AI\.agents\skills" | ForEach-Object {
    New-Item -ItemType SymbolicLink -Force -Path ".agents\skills\$($_.Name)" -Target "..\..\Nievo-AI\.agents\skills\$($_.Name)"
  }
  ```

---

### Step 3.4: Initialize and Link Agents into `.agents/agents/`

Ensure `.agents/agents/` exists in your host project and link each custom agent `.md` file from `Nievo-AI/.agents/agents/`:

- **Linux / macOS (Bash)**:
  ```bash
  mkdir -p .agents/agents

  # Link an individual agent (e.g., git-admin)
  ln -sf ../../Nievo-AI/.agents/agents/git-admin.md .agents/agents/git-admin.md

  # Or batch-link all agents
  for agent in Nievo-AI/.agents/agents/*.md; do
    [ -e "$agent" ] && ln -sf "../../$agent" ".agents/agents/$(basename "$agent")"
  done
  ```

- **Windows (PowerShell - run as Administrator or with Developer Mode)**:
  ```powershell
  New-Item -ItemType Directory -Force -Path ".agents\agents"

  # Link an individual agent (e.g., git-admin)
  New-Item -ItemType SymbolicLink -Force -Path ".agents\agents\git-admin.md" -Target "..\..\Nievo-AI\.agents\agents\git-admin.md"

  # Or batch-link all agents
  Get-ChildItem -File -Filter "*.md" -Path "Nievo-AI\.agents\agents" | ForEach-Object {
    New-Item -ItemType SymbolicLink -Force -Path ".agents\agents\$($_.Name)" -Target "..\..\Nievo-AI\.agents\agents\$($_.Name)"
  }
  ```

- **Windows (CMD)**:
  ```cmd
  mkdir .agents\agents
  mklink .agents\agents\git-admin.md ..\..\Nievo-AI\.agents\agents\git-admin.md
  ```

---

### Step 3.5: Link All Multi-AI Provider Directories to the `.agents/` Hub (Mandatory — All 15 Links)

Create all **15 relative virtual symlinks** connecting every supported AI CLI/IDE directory to the `.agents/` hub (always configure **all 15 links together**, even if you currently use only one provider):

| Provider / IDE | Symlinks Created | Relative Targets |
| :--- | :--- | :--- |
| **Gemini CLI / Antigravity** | `.gemini/skills`, `.gemini/agents` | `../.agents/skills`, `../.agents/agents` |
| **Anthropic Claude Code** | `.claude/skills`, `.claude/agents` | `../.agents/skills`, `../.agents/agents` |
| **OpenAI Codex CLI** | `.codex/skills`, `.codex/agents` | `../.agents/skills`, `../.agents/agents` |
| **OpenCode (DeepSeek / Multi-Model)** | `.opencode/skills`, `.opencode/agents` | `../.agents/skills`, `../.agents/agents` |
| **Roo Code (DeepSeek / Multi-Model)** | `.roo/skills` | `../.agents/skills` |
| **Cline (DeepSeek / Multi-Model)** | `.cline/skills` | `../.agents/skills` |
| **GitHub Copilot** | `.github/skills`, `.github/agents` | `../.agents/skills`, `../.agents/agents` |
| **Cursor** | `.cursor/skills`, `.cursor/agents` | `../.agents/skills`, `../.agents/agents` |
| **Windsurf** | `.windsurf/skills` | `../.agents/skills` |

- **Linux / macOS (Bash)**:
  ```bash
  mkdir -p .gemini .claude .codex .opencode .roo .cline .github .cursor .windsurf
  for d in .gemini .claude .codex .opencode .github .cursor; do
    ln -sfn ../.agents/skills "$d/skills"
    ln -sfn ../.agents/agents "$d/agents"
  done
  for d in .roo .cline .windsurf; do
    ln -sfn ../.agents/skills "$d/skills"
  done
  ```

- **Windows (PowerShell — run as Administrator or with Developer Mode)**:
  ```powershell
  New-Item -ItemType Directory -Force -Path ".gemini",".claude",".codex",".opencode",".roo",".cline",".github",".cursor",".windsurf" | Out-Null
  foreach ($d in @(".gemini",".claude",".codex",".opencode",".github",".cursor")) {
    New-Item -ItemType SymbolicLink -Force -Path "$d\skills" -Target "..\.agents\skills"
    New-Item -ItemType SymbolicLink -Force -Path "$d\agents" -Target "..\.agents\agents"
  }
  foreach ($d in @(".roo",".cline",".windsurf")) {
    New-Item -ItemType SymbolicLink -Force -Path "$d\skills" -Target "..\.agents\skills"
  }
  ```

- **Windows (CMD)**:
  ```cmd
  for %d in (.gemini .claude .codex .opencode .roo .cline .github .cursor .windsurf) do @if not exist %d mkdir %d
  for %d in (.gemini .claude .codex .opencode .github .cursor) do @(mklink /D %d\skills ..\.agents\skills & mklink /D %d\agents ..\.agents\agents)
  for %d in (.roo .cline .windsurf) do @mklink /D %d\skills ..\.agents\skills
  ```

---

## 4. Adendo Obrigatório: Registro de Novas Skills e Agentes

> [!IMPORTANT]
> **Adendo: Criação de Link Simbólico no Hub `.agents/` para Cada Nova Skill ou Agente**
>
> Como as pastas `.agents/skills/` e `.agents/agents/` do projeto hospedeiro são diretórios locais (e não links simbólicos das pastas inteiras), **sempre que uma nova skill ou um novo agente customizado for adicionado no submódulo `Nievo-AI`**, um novo link simbólico correspondente **DEVE** ser criado em `.agents/skills/` ou `.agents/agents/` no projeto consumidor. Graças à topologia Hub-and-Spoke (Step 3.5), registrar o link uma única vez em `.agents/` o torna imediatamente visível para **todas** as IAs (`.gemini/`, `.claude/`, `.codex/`, `.opencode/`, `.roo/`, `.cline/`, `.github/`, `.cursor/`, `.windsurf/`).
>
> **Exemplo Prático (Skill)**:
> Se uma nova skill chamada `security-audit` for criada em `Nievo-AI/.agents/skills/security-audit`:
> 1. No projeto hospedeiro, execute:
>    ```bash
>    # Linux / macOS
>    ln -sfn ../../Nievo-AI/.agents/skills/security-audit .agents/skills/security-audit
>
>    # Windows (PowerShell)
>    New-Item -ItemType SymbolicLink -Force -Path ".agents\skills\security-audit" -Target "..\..\Nievo-AI\.agents\skills\security-audit"
>    ```
> 2. Sem este passo, os assistentes/CLIs de IA **não detectarão** a nova skill no projeto hospedeiro.
>
> **Exemplo Prático (Agente Customizado)**:
> Se um novo agente chamado `git-admin.md` for adicionado em `Nievo-AI/.agents/agents/git-admin.md`:
> 1. No projeto hospedeiro, execute:
>    ```bash
>    # Linux / macOS
>    ln -sf ../../Nievo-AI/.agents/agents/git-admin.md .agents/agents/git-admin.md
>
>    # Windows (PowerShell)
>    New-Item -ItemType SymbolicLink -Force -Path ".agents\agents\git-admin.md" -Target "..\..\Nievo-AI\.agents\agents\git-admin.md"
>    ```
> 2. Sem este passo, os assistentes/CLIs de IA **não detectarão** o novo agente customizado no projeto hospedeiro.

---

## 5. Verification (Verificação dos Links e Diretrizes Multi-IA)

To verify that all symbolic links and multi-AI directives are correctly configured and resolve without broken pointers:

- **Linux / macOS**:
  ```bash
  # Check zero broken symlinks across the entire workspace
  find . -path ./.git -prune -o -type l ! -exec test -e {} \; -print

  # Check AI link, .agents hub, and multi-AI virtual links
  ls -la AI .agents/skills/ .agents/agents/
  ls -la .gemini .claude .codex .opencode .roo .cline .github/skills .github/agents .cursor/skills .cursor/agents .windsurf

  # Spot-check multi-AI skill and agent resolution
  test -e .claude/skills/setup/SKILL.md && \
  test -e .codex/skills/git-branch/SKILL.md && \
  test -e .opencode/agents/git-admin.md && echo "Multi-AI resolution OK"

  # Check all 8 multi-AI directive files exist and have zero drift from the canonical template
  python3 Nievo-AI/AI/skills/setup/scripts/generate_directives.py --check
  ```

- **Windows (PowerShell)**:
  ```powershell
  Get-Item AI | Select-Object Name, LinkType, Target
  Get-ChildItem .agents\skills,.agents\agents | Select-Object FullName, LinkType, Target
  foreach ($d in @(".gemini",".claude",".codex",".opencode",".roo",".cline",".github",".cursor",".windsurf")) {
    Get-ChildItem $d -ErrorAction SilentlyContinue | Where-Object { $_.LinkType -eq "SymbolicLink" } | Select-Object FullName, Target
  }
  Test-Path .claude\skills\setup\SKILL.md, .codex\skills\git-branch\SKILL.md, .opencode\agents\git-admin.md
  ```

### Submodule Branch Verification (Mandatory `develop`)

Run on Linux/macOS or Windows (PowerShell) in the host project root — **both commands must output `develop`**:

```bash
# Verify Nievo-AI submodule tracks and is checked out on branch develop
git config -f .gitmodules --get submodule.Nievo-AI.branch
git -C Nievo-AI branch --show-current
```

---

## 6. MCP Server (Docker MCP Gateway + Stitch) & Skill `setup`

All NIEVO MCP configurations are **strictly project-scoped (never global)** and live inside the consumer repository under `.agents/plugins/nievo/` and `mcp_secrets.env` (protected by `.gitignore`).

- **`nievo_ai`**: **Docker MCP Gateway** running servers from the official Docker MCP catalog (`https://desktop.docker.com/mcp/catalog/v3/catalog.yaml`) with `--servers brave,github-official,postman,gemini-api-docs,docker-docs,javadocs,terraform` and project-local `--secrets "[[PROJECT_ROOT]]/mcp_secrets.env"`.
- **`stitch`**: Remote **Streamable HTTP** MCP server (`https://stitch.googleapis.com/mcp`) for UI/design workflows with Google Stitch.

> [!IMPORTANT]
> **Why `--catalog` + `--servers` + `--secrets` Instead of `--profile` + `--secrets`**:
> In `docker-mcp v0.44.3+`, `--profile` is **mutually exclusive** with `--secrets`, `--catalog`, and `--servers` (`cannot use --profile with ... --secrets ...`). Using `--catalog` + `--servers` + `--secrets` ensures 100% project-scoped secrets on **Linux (without Docker Desktop / `docker pass`)** and **Windows**, and already includes `github-official` (no separate GitHub MCP entry needed).

### Automated Full Onboarding (`setup` Skill — Multi-AI)

Use the `setup` skill ([AI/skills/setup/setup.md](AI/skills/setup/setup.md) / `.agents/skills/setup/SKILL.md`) to interactively configure the full multi-AI NIEVO environment on **Linux** or **Windows**. Its workflow **always starts by creating the project-scoped MCP mold and always configures ALL multi-AI directives and virtual links**:

1. **`.gitignore` Guard & Secrets Mold**: Ensures `mcp_secrets.env`, `.agents/plugins/nievo/mcp_config.json`, `.mcp.json`, and `.cursor/mcp.json` are ignored by Git before generating `mcp_secrets_example.txt` and copying it to `mcp_secrets.env`.
2. **Plugin-Scoped MCP Config & Local Multi-AI MCP Links**: Scaffolds `.agents/plugins/nievo/plugin.json`, `.agents/plugins/nievo/mcp_config.example.json`, and `.agents/plugins/nievo/mcp_config.json` (`nievo_ai` + `stitch`) pointing `--secrets` to the local project's `mcp_secrets.env`, plus local symlinks `.mcp.json` (Claude Code) and `.cursor/mcp.json` (Cursor).
3. **Docker MCP CLI Plugin**: Guides `docker-mcp` CLI plugin installation (Linux & Windows) and optional extra server / `--config` customization.
4. **Submodule, All 8 Multi-AI Directives & All 15 Hub-and-Spoke Symlinks**: Initializes/enforces `./Nievo-AI/` strictly on branch `develop`, scaffolds all 8 directive files (`GEMINI.md`, `CLAUDE.md`, `AGENTS.md`, `DEEPSEEK.md`, `.github/copilot-instructions.md`, `.cursor/rules/nievo-rules.mdc`, `.windsurf/rules/nievo-rules.md`, `.clinerules/nievo-rules.md`), creates cross-platform relative symbolic links (`AI/`, `.agents/`, and all 15 provider spokes), and validates everything with `--dry-run`.

---

### Manual Setup (Linux & Windows — Project-Scoped Only)

#### Step 6.1: Install the `docker-mcp` CLI Plugin

- **Linux (`amd64` / `arm64`)**:
  ```bash
  mkdir -p ~/.docker/cli-plugins

  # x86_64 (amd64)
  curl -fsSL https://github.com/docker/mcp-gateway/releases/download/v0.44.3/docker-mcp-linux-amd64.tar.gz \
    | tar -xz -C ~/.docker/cli-plugins/

  # Or ARM64 (arm64)
  # curl -fsSL https://github.com/docker/mcp-gateway/releases/download/v0.44.3/docker-mcp-linux-arm64.tar.gz \
  #   | tar -xz -C ~/.docker/cli-plugins/

  chmod +x ~/.docker/cli-plugins/docker-mcp
  docker mcp version
  ```

- **Windows — Option A (Recommended: Docker Desktop)**:
  1. Start **Docker Desktop for Windows**.
  2. Enable **MCP Toolkit** under **Settings > Features / Beta features**.
  3. Validate in PowerShell: `docker mcp version`.

- **Windows — Option B (Standalone PowerShell CLI)**:
  ```powershell
  New-Item -ItemType Directory -Force -Path "$env:USERPROFILE\.docker\cli-plugins" | Out-Null

  # x64 (amd64) — replace amd64 with arm64 for ARM64
  curl.exe -fsSL -L "https://github.com/docker/mcp-gateway/releases/download/v0.44.3/docker-mcp-windows-amd64.tar.gz" -o "$env:TEMP\docker-mcp.tar.gz"
  tar -xzf "$env:TEMP\docker-mcp.tar.gz" -C "$env:USERPROFILE\.docker\cli-plugins"
  Remove-Item "$env:TEMP\docker-mcp.tar.gz"
  docker mcp version
  ```

#### Step 6.2: Prepare `.gitignore`, `mcp_secrets.env`, `.agents/plugins/nievo/` & Multi-AI MCP Links

1. Add the project-local secret, machine-specific config, and local multi-AI MCP link files to `.gitignore` **before** creating `mcp_secrets.env`:
   ```gitignore
   mcp_secrets.env
   .agents/plugins/nievo/mcp_config.json
   .mcp.json
   .cursor/mcp.json
   ```

2. Copy the mold [AI/skills/setup/templates/mcp_secrets_example.txt](AI/skills/setup/templates/mcp_secrets_example.txt) to `mcp_secrets_example.txt` and `mcp_secrets.env` in your project root:
   ```bash
   # Linux (Bash)
   cp Nievo-AI/AI/skills/setup/templates/mcp_secrets_example.txt mcp_secrets_example.txt
   cp mcp_secrets_example.txt mcp_secrets.env
   chmod 600 mcp_secrets.env
   ```
   ```powershell
   # Windows (PowerShell)
   Copy-Item Nievo-AI\AI\skills\setup\templates\mcp_secrets_example.txt mcp_secrets_example.txt
   Copy-Item mcp_secrets_example.txt mcp_secrets.env
   ```

3. Create `.agents/plugins/nievo/plugin.json`:
   ```json
   {
     "name": "nievo",
     "repository": "https://github.com/pedrovtof/Nievo-Skills"
   }
   ```

4. Create `.agents/plugins/nievo/mcp_config.example.json` (template) and `.agents/plugins/nievo/mcp_config.json` (git-ignored, using your project's absolute path to `mcp_secrets.env` and your local Stitch API key):
   ```json
   {
     "mcpServers": {
       "nievo_ai": {
         "command": "docker",
         "args": [
           "mcp",
           "gateway",
           "run",
           "--catalog",
           "https://desktop.docker.com/mcp/catalog/v3/catalog.yaml",
           "--servers",
           "brave,github-official,postman,gemini-api-docs,docker-docs,javadocs,terraform",
           "--secrets",
           "[[PROJECT_ROOT]]/mcp_secrets.env"
         ]
       },
       "stitch": {
         "type": "http",
         "url": "https://stitch.googleapis.com/mcp",
         "headers": {
           "X-Goog-Api-Key": "[[SUA_CHAVE_API_STITCH]]"
         }
       }
     }
   }
   ```
   - On **Linux**, set `"[[PROJECT_ROOT]]/mcp_secrets.env"` to e.g. `"/path/to/your-project/mcp_secrets.env"`.
   - On **Windows**, set it to e.g. `"C:\\path\\to\\your-project\\mcp_secrets.env"` (or `"C:/path/to/your-project/mcp_secrets.env"`).
   - To enable extra catalog servers (e.g. `kubernetes`, `kubectl-mcp-server`, `prometheus`, `sonarqube`, `dockerhub`, `clickhouse`, `redis`, `mcp-discord`, `mcp-reddit`, `openapi-schema`), add them to `--servers` and, if local non-secret configuration is needed, pass `"--config", "[[PROJECT_ROOT]]/.agents/plugins/nievo/mcp_servers_config.yaml"`.

5. Link `.mcp.json` (Claude Code) and `.cursor/mcp.json` (Cursor) to the local `.agents/plugins/nievo/mcp_config.json` (both git-ignored):
   ```bash
   # Linux / macOS (Bash)
   ln -sf .agents/plugins/nievo/mcp_config.json .mcp.json
   mkdir -p .cursor
   ln -sf ../.agents/plugins/nievo/mcp_config.json .cursor/mcp.json
   ```
   ```powershell
   # Windows (PowerShell)
   New-Item -ItemType SymbolicLink -Force -Path ".mcp.json" -Target ".agents\plugins\nievo\mcp_config.json"
   New-Item -ItemType Directory -Force -Path ".cursor" | Out-Null
   New-Item -ItemType SymbolicLink -Force -Path ".cursor\mcp.json" -Target "..\.agents\plugins\nievo\mcp_config.json"
   ```

#### Step 6.3: Validate & Reload Your AI IDE / CLI

```bash
# Linux (Bash)
git check-ignore -v mcp_secrets.env .agents/plugins/nievo/mcp_config.json .mcp.json .cursor/mcp.json
python3 -m json.tool .agents/plugins/nievo/plugin.json >/dev/null && echo "plugin.json OK"
python3 -m json.tool .agents/plugins/nievo/mcp_config.json >/dev/null && echo "mcp_config.json OK"
python3 -m json.tool .mcp.json >/dev/null && echo ".mcp.json OK"
python3 -m json.tool .cursor/mcp.json >/dev/null && echo ".cursor/mcp.json OK"
docker mcp gateway run \
  --catalog https://desktop.docker.com/mcp/catalog/v3/catalog.yaml \
  --servers brave,github-official,postman,gemini-api-docs,docker-docs,javadocs,terraform \
  --secrets "$PWD/mcp_secrets.env" \
  --dry-run
```

```powershell
# Windows (PowerShell)
git check-ignore -v mcp_secrets.env .agents/plugins/nievo/mcp_config.json .mcp.json .cursor/mcp.json
Get-Content .\.agents\plugins\nievo\plugin.json -Raw | ConvertFrom-Json | Out-Null; "plugin.json OK"
Get-Content .\.agents\plugins\nievo\mcp_config.json -Raw | ConvertFrom-Json | Out-Null; "mcp_config.json OK"
Get-Content .\.mcp.json -Raw | ConvertFrom-Json | Out-Null; ".mcp.json OK"
Get-Content .\.cursor\mcp.json -Raw | ConvertFrom-Json | Out-Null; ".cursor/mcp.json OK"
docker mcp gateway run `
  --catalog https://desktop.docker.com/mcp/catalog/v3/catalog.yaml `
  --servers brave,github-official,postman,gemini-api-docs,docker-docs,javadocs,terraform `
  --secrets "$((Get-Location).Path)\mcp_secrets.env" `
  --dry-run
```

After `--dry-run` exits `0`, reload Antigravity (**Additional Options (...) > MCP Servers** to confirm `nievo_nievo_ai` and `nievo_stitch`), Claude Code (`.mcp.json`), or Cursor (`.cursor/mcp.json`).

#### Quick Troubleshooting

| Erro observado | Causa | Solução |
| :--- | :--- | :--- |
| `cannot use --profile with ... --secrets ...` | No `docker-mcp v0.44.3+`, `--profile` é mutuamente exclusivo com `--secrets`, `--catalog` e `--servers` | Usar `--catalog https://desktop.docker.com/mcp/catalog/v3/catalog.yaml --servers ... --secrets "[[PROJECT_ROOT]]/mcp_secrets.env"` |
| `Reading catalog from [docker-mcp.yaml]` e `0 tools listed` | `--servers` sem `--catalog` procura `docker-mcp.yaml` local inexistente | Passar `--catalog https://desktop.docker.com/mcp/catalog/v3/catalog.yaml` |
| `docker: Error response from daemon: no command specified` | Tentativa de rodar um profile OCI com `docker run` | Usar `docker mcp gateway run --catalog ... --servers ... --secrets "[[PROJECT_ROOT]]/mcp_secrets.env"` |
| `docker: unknown command: docker mcp` | Plugin `docker-mcp` ausente em `cli-plugins` | Instalar seguindo o **Step 6.1** (Linux ou Windows) |
| `docker pass has not been installed` | Ambiente sem Docker Desktop / `docker pass` | Já resolvido pelo padrão do projeto passando `--catalog` + `--servers` + `--secrets "[[PROJECT_ROOT]]/mcp_secrets.env"` |
| `Chave ou segredo exposto em arquivo untracked` | `.gitignore` sem as regras locais | Garantir `mcp_secrets.env`, `.agents/plugins/nievo/mcp_config.json`, `.mcp.json` e `.cursor/mcp.json` no `.gitignore` e versionar apenas `mcp_secrets_example.txt` e `mcp_config.example.json` |
| `Submódulo Nievo-AI em main, outra branch ou HEAD detached` | Submódulo adicionado sem `-b develop` ou atualizado fora da branch obrigatória | Executar `git submodule set-branch --branch develop Nievo-AI && git submodule sync -- Nievo-AI && git -C Nievo-AI fetch origin develop && git -C Nievo-AI checkout develop && git -C Nievo-AI pull --ff-only origin develop` |

### Git Skills & Official GitHub MCP Integration

All five Git skills (`AI/skills/git/*.md`, exposed via `.agents/skills/git-*/SKILL.md` and `.agents/skills/github-card/SKILL.md`) are configured to work natively with the **`github-official`** server inside the project-scoped **`nievo_ai`** Docker MCP Gateway (using `gh` CLI as complement/fallback and local/Markdown fallbacks when unauthenticated):

| Skill | Official GitHub MCP (`github-official`) Role | Local-Only Git Boundary | Fallback (`gh` / Manual) |
| :--- | :--- | :--- | :--- |
| **`github-card`** | Asks permission when no card is provided, validates existing cards (`issue_read` / `get_issue`, `list_issues`), creates Issues (`issue_write` / `create_issue`), and links them to the passed board (`projects`) | Zero local `git checkout -b`, `git add`, `git commit`, `git push`, or `changelog.md` edits | `gh issue create`, `gh project list`/`view`/`item-add`, GraphQL `addProjectV2ItemById`, manual card Markdown |
| **`git-branch`** | Read-only discovery of remote branches (`list_branches`), issue/card metadata (`issue_read` / `get_issue`), and boards (`projects` when enabled) | Branch creation strictly via `git checkout -b` after user confirmation (no `create_branch` / MCP writes) | `git ls-remote`, `gh repo view`, `gh issue view`, `gh api graphql` / `gh project list` |
| **`git-commit`** | Optional read-only card (`issue_read` / `get_issue`) and author (`get_me`) verification for footers and `changelog.md` | Staging and committing strictly via local `git add` / `git commit` (no `git pull`, `git push`, or MCP file writes) | `git config user.name`, `gh issue view`, offline local commit |
| **`git-push-request`** | Remote branch/card/board validation (`list_branches`, `issue_read` / `get_issue`) and existing-PR check (`list_pull_requests`, `update_pull_request`) | Remote sync (`git pull`), `changelog.md`-only conflict auto-resolution, diff inspection, and `git push -u origin` (never MCP `push_files`) | `git ls-remote`, `gh issue view`, `gh pr list`, `gh pr edit`, formatted PR Markdown |
| **`git-pull-request`** | Duplicate PR guard (`list_pull_requests`), PR creation (`create_pull_request`), PR updates (`update_pull_request`), and review/check inspection (`pull_request_read`) | Quality gate checks and `git push -u origin` before PR creation (never auto-merges via `merge_pull_request`) | `gh pr list`, `gh pr create`, `gh pr edit`, `gh pr view` / `gh pr checks`, manual Markdown |

### Postman Skill & Postman MCP Integration

The **`postman`** skill ([AI/skills/documentation/postman/postman.md](AI/skills/documentation/postman/postman.md), exposed via `.agents/skills/postman/SKILL.md`) integrates with the **`postman`** server inside the project-scoped **`nievo_ai`** Docker MCP Gateway (using `postman.postman-api-key` from `mcp_secrets.env`) and is automatically orchestrated by `documentation-orchestrator` and `documentation-admin` whenever HTTP endpoints are created or modified:

- **Automatic Workspace & Nested Single-Segment Folder Chain**: Creates the project Workspace (e.g., `Nievo-portal`) if missing and maps every route segment to a true nested folder chain `[[module]] -> [[route segments]] -> [[action_name]]` regardless of stack (e.g., `Nievo.Portal.Core` with `POST` and `DELETE` on `/api/public/v1/User/banks` -> `core -> api -> public -> v1 -> User -> banks -> create_user_bank` and `delete_user_bank`), with zero `/` in folder names, zero HTTP-verb folders, and case-insensitive trailing-slash deduplication.
- **`LOCAL` Environment Only & Reusable Variables**: Auto-creates (or non-destructively merges) **exclusively** the **`LOCAL`** environment in the workspace for reusable variables (`host_[[module]]`, `host_port_[[module]]`, `bearer_token_[[module]]`, `default_page`, `default_page_size`), referencing them with `{{...}}` while keeping endpoint-specific fields literal — **never** reading or modifying `DEV`, `QA`, `STAGING`, `PROD`, or any non-`LOCAL` Postman environment, and **never** reading project `.env` / `.env.*` / `mcp_secrets.env` files.
- **`success` Request & Non-Idempotency Note**: Creates a `{{host_*}}:{{host_port_*}}` + `cURL`-documented `success` request and explicitly notes first-run / uniqueness caveats when repeating the same payload cannot succeed (e.g., user creation).
- **`/testes/` Folder (`error_*` & `stress_*`)**: Creates one `error_[[enum_name]]_[[expected_status]]` request per application error ENUM handled by the endpoint (e.g., `error_user_already_exists_400`) alongside contextual `stress_[[scenario]]_[[expected_status]]` pressure tests.
- **Mandatory Non-Empty Request URLs & Read-Only Post-Upsert Audit**: Enforces an explicit, complete, non-empty URL on **100% of requests** (`success`, every `error_*`, and every `stress_*` — never omitted, never inherited implicitly, never `cURL`-only in `description`), aligning payloads strictly with the active MCP tool schema (Collection v2.1.0 `request.url` with mandatory `raw`, `host`, `port`, `path`, `query`/`variable` for `createCollection`/`putCollection` vs. flat top-level `url`, `headerData`, `queryParams`, `dataMode`/`rawModeData` for `createCollectionRequest`/`updateCollectionRequest`) and verifying all persisted requests via read-only `getCollection`/`getCollectionRequest` inspection (auto-repairing any blank URL immediately, with zero HTTP execution).
- **Autonomous Execution & Atomic Upsert**: Runs fully autonomously without pausing for user confirmation/review gates before creating Postman requests or `/testes/` items, preferring a single atomic non-destructive Collection v2.1.0 upsert (`createCollection` / `putCollection`) over repetitive per-request writes.
- **Strict Creation-Only Boundary**: Creates and updates Postman artifacts (or emits Collection v2.1.0 JSON + `cURL` fallback when MCP is unavailable) **without executing requests or validating runtime responses**.

### Locust Skill & Per-Endpoint Mass Testing

The **`locust`** skill ([AI/skills/documentation/locust/locust.md](AI/skills/documentation/locust/locust.md), exposed via `.agents/skills/locust/SKILL.md`) is orchestrated by `documentation-orchestrator` and `documentation-admin` whenever HTTP endpoints are created or modified:

- **Service-Local Root (`[[SERVICE_FOLDER]]/locust/`)**: Places load-test suites inside the owning service folder alongside its entrypoint/project file (e.g., `.NET` `Projeto.Exemplo/locust/` next to `Projeto.Exemplo.csproj`/`Program.cs`, or Python `src/locust/` next to `main.py`), keeping shared configuration, payload generators, and `StandardMassLoadShape` in `common/` (`config.py`, `generators.py`, `shape.py`).
- **Zero-Shadowing PEP 420 Layout**: Never creates `[[SERVICE_FOLDER]]/locust/__init__.py` so `from locust import ...` always resolves to installed PyPI `locust`.
- **Per-Endpoint Isolation Mirroring Postman**: Creates one standalone `locustfile.py` per endpoint under `[[SERVICE_FOLDER]]/locust/[[route_segments]]/[[action_name]]/locustfile.py` (`snake_case`, zero `/` in folder names, zero HTTP-verb folders, case-insensitive deduplication) plus a service-level aggregator `locustfile.py` and `README.md`.
- **Mandatory 5,000-Call Stepped `LoadTestShape` (2.5 Minutes)**: Enforces `StandardMassLoadShape` starting at **10** active calls and increasing by **+250** every **5 seconds** up to **5,000** (`t = 100s` to `150s`), terminating at **150 seconds** (`2.5` minutes) with `FastHttpUser` and `constant_pacing(1.0)`.
- **Contract-, Validator- & DB-Compliant Random Generators (`common/generators.py`)**: Inspects each endpoint's Request DTOs, API validators (FluentValidation, DataAnnotations, Pydantic, Zod/Joi, Bean Validation, Go `validator`), Enums, and database schema/migrations (`UNIQUE`, `VARCHAR(N)`, `NUMERIC(p, s)`, `NOT NULL`, `CHECK`, `FOREIGN KEY`) to build lightweight thread- and fork-safe pure-stdlib per-request payload factories (per-thread/PID `random.Random` via `threading.local()` + `secrets.randbits(64)`, `threading.Lock`-guarded per-PID LCG for valid Mod-11 CPF/CNPJ, lock-free `time.time_ns()` + `uuid4()` unique length-clamped emails/codes, bounded names, business-rule passwords with required special characters and confirmation fields, phones, age-bounded ISO birth dates, finite precision-bounded decimals, enum values, runtime FK ID pools via `LOCUST_[[ENTITY]]_IDS`, and explicit `ValueError` input/env guards) that prevent both API `400`/`422` rejections and database constraint errors.
- **Creation-Only & Static Verification**: Discovers ports only from safe configs (zero `.env*` reads), verifies syntax, shape ticks, config positive-int env guards, and offline multi-threaded concurrency (`ThreadPoolExecutor`) / edge-case generator invariants via `python3 -m py_compile` and offline assertions, and **never** executes live `locust` runs.

---

## 7. Custom Agents

Custom agents live canonically under `AI/agents/` and are exposed to all supported AI CLIs/IDEs via the `.agents/agents/` hub and multi-AI virtual symlinks (`.gemini/agents`, `.claude/agents`, `.codex/agents`, `.opencode/agents`, `.github/agents`, `.cursor/agents`):

| Agent | Source | Symlink | Purpose |
| :--- | :--- | :--- | :--- |
| **`devops-admin`** | [AI/agents/devops-admin.md](AI/agents/devops-admin.md) | `.agents/agents/devops-admin.md` | Orchestrates DevOps infrastructure and local setup through the applicable registered skills for Docker, Kubernetes, CI/CD, networking, observability, secrets, storage, databases, TLS, local Terraform, linting, and Git submodules. Follows skill-specific confirmation, collision, secret-safety, persistence, `NetworkPolicy`/`Ingress` edge-block validation, restricted host-volume pre-creation alerts (`chmod 700` + non-root `chown`), and read-only validation rules. |
| **`documentation-admin`** | [AI/agents/documentation-admin.md](AI/agents/documentation-admin.md) | `.agents/agents/documentation-admin.md` | Inspects branch diffs and codebase changes, searches `Documentation/config/docs/`, updates or scaffolds MkDocs docs and navigation, and orchestrates `documentation-orchestrator`, `dbdiagram-database-diagram`, `mermaid-class-diagram`, `mermaid-sequence-diagram`, `mermaid-use-case-diagram`, `mermaid-decision-flow`, `postman` (creation-only MCP sync), and `locust` (creation-only per-endpoint mass tests). |
| **`dotnet-admin`** | [AI/agents/dotnet-admin.md](AI/agents/dotnet-admin.md) | `.agents/agents/dotnet-admin.md` | Orchestrates end-to-end Python Alembic migrations (`python-alembic-gen-entity`, `python-alembic-gen-keys`, `python-alembic-gen-index`, `python-alembic-gen-insert`) and .NET backend engineering (`dotnet-gen-startup`, `dotnet-gen-context`, `dotnet-gen-entity`, `dotnet-gen-controller`, `dotnet-gen-service`, `dotnet-gen-test`) while enforcing standardized `Program.cs`/`Startup.cs` API bootstrap (DotNetEnv, FluentValidation `CascadeMode.Stop`, CORS, standardized ModelState/JWT/GlobalException pipeline, Swagger + XML docs + Bearer auth, and single-lifetime DI groups), per-`.csproj` two-tier DBMS contexts (abstract mother context per DBMS + concrete instance/database contexts, with .NET 8+ keyed singleton `IConnectionMultiplexer` per physical Redis instance), mandatory audit columns, `active = true` filtering, project-first template discovery with interactive prompts when missing (`[[WriteDbContext]]`/`[[ReadDbContext]]`, service-owned `[[AuthService]]`, `[[ApiSuccessResponse]]`, `[[PaginatedResponseBase]]<T>`, `[[ApiErrorResponse]]`, `[[ApiErrorItem]]`, `[[ApiErrorsEnum]]`, `[[ServiceTestBase]]`, `[[DbContextTestFactory]]`), `ControllerBase` on Web API Controllers and decoupled Services (no `Controller`/`ControllerBase` inheritance, concrete `ObjectResult` returns), EF Core ORM (simple single-table `&&`-only / `IN`) vs. parameterized Dapper SQL (`JOIN`s and complex `AND`/`OR` queries/updates/deletes) split, Response contracts, simple and flat `FluentValidation` request validators (direct built-in rules), and full xUnit test coverage using native `Assert.*` assertions only. |
| **`git-admin`** | [AI/agents/git-admin.md](AI/agents/git-admin.md) | `.agents/agents/git-admin.md` | Validates the current repository and GitHub Project/Board via Official GitHub MCP (Docker MCP Gateway) and GitHub CLI (`gh`), asks the user **only for the card** (invoking `github-card` to ask permission and create a card on the board when none is provided), honors pre-approved branch+base confirmation forwarded by `nievo-orchestrator` (requiring explicit confirmation in all other cases), and orchestrates `github-card`, `git-branch`, `git-commit`, `git-push-request`, and `git-pull-request` (skipping branch creation when the topic branch already exists). |
| **`javascript-front-admin`** | [AI/agents/javascript-front-admin.md](AI/agents/javascript-front-admin.md) | `.agents/agents/javascript-front-admin.md` | Dynamically inspects available `javascript-gen-*` frontend skill stacks, asks the user in a friendly way which stack and standards to use, and orchestrates `javascript-gen-next-mui-material-*` (`setup`, `theme`, `text`, `templates`, `component`, `page`, `test`) plus future frontend stacks (`react-mui-material`, `angular`, `vue`). |
| **`nievo-orchestrator`** | [AI/agents/nievo-orchestrator.md](AI/agents/nievo-orchestrator.md) | `.agents/agents/nievo-orchestrator.md` | Master workflow orchestrator (`mainAgent: true`, `subagent: false`) that coordinates end-to-end delivery across `dotnet-admin`, `javascript-front-admin`, `devops-admin`, `documentation-admin`, `git-admin`, and extensible domain agents using manifest-only routing (without reading full `AI/agents/*.md` files), stage-appropriate model selection (`flash` vs `inherit`/`pro`), trivial documentation fast-path, consolidated branch confirmation forwarding, interactive human gate mediation via `send_message`, and inter-stage quality gates. |

> [!NOTE]
> **Explicit Permission Profiles**:
> - `nievo-orchestrator` operates in **delegation-only** mode (`invoke_subagent`, `manage_subagents`, `define_subagent`, `read_file`, `send_message`, `ask_question`, `update_steps`, `manage_task`, `schedule`, `search_web`) with `inheritCustomizations: true` and `inheritMcp: true`, without direct file-write or shell execution tools.
> - `dotnet-admin`, `javascript-front-admin`, `devops-admin`, `documentation-admin`, and `git-admin` explicitly enable `read_file`, `write_file`, `edit_file`, and `run_command` under `commandExecutionPolicy: sandbox`, alongside `send_message`, `manage_task`, `ask_question`, `update_steps`, `search_web`, `inheritCustomizations: true`, and `inheritMcp: true`.

> [!WARNING]
> **Comportamento de `tools:` no Anthropic Claude Code (`.claude/agents/`)**:
> Os 6 arquivos canônicos em `AI/agents/*.md` mantêm intencionalmente o campo `tools:` com os identificadores nativos do Antigravity (ex.: `read_file`, `write_file`, `edit_file`, `run_command`) e são expostos via `.claude/agents` -> `../.agents/agents`. No **Claude Code**, o campo `tools:` do frontmatter de subagents atua como uma **whitelist estrita** de nomes de ferramentas (onde o Claude Code usa nomes como `Read`, `Write`, `Edit`, `Bash`). Portanto:
> - `CLAUDE.md`, `AI/Rules.md` e todas as 56 skills via `.claude/skills/` funcionam nativamente sem qualquer restrição no Claude Code.
> - Ao acionar um subagent customizado de `.claude/agents/` diretamente no Claude Code, ferramentas que não correspondam exatamente aos nomes do Claude Code podem ser filtradas pela whitelist — neste caso, execute diretamente via skills (`.claude/skills/`) ou adapte localmente os nomes de `tools:` se precisar de subagents nativos no Claude Code.

> [!NOTE]
> **Padrão Universal de Placeholders (`[[PLACEHOLDER]]`)**:
> Para máxima compatibilidade com parsers XML/Markdown de modelos **Anthropic (Claude)**, **OpenAI (Codex/GPT)**, **DeepSeek** e **Google (Gemini)**, todos os placeholders de substituição em `AI/`, `manifest/` e `README.md` utilizam a sintaxe **`[[NAME_OF_SOMETHING]]`** (ex.: `[[ApiSuccessResponse]]`, `[[PROJECT_ROOT]]`, `[[module]]`, `[[PaginatedResponseBase]]<T>`, `DbSet<[[Name]]Entity>`, `{{host_[[module]]}}`). Sintaxes reais de código e markup permanecem intactas (generics C# reais como `Task<IActionResult>`, tags JSX/MUI como `<Box ...>`, estereótipos UML/Mermaid como `<<interface>>` e variáveis de runtime do Postman em `{{...}}`).

---

## 8. Frontend Skills (`javascript-gen-next-mui-material-*`)

Canonical JavaScript frontend skills for **Next.js + Material UI (MUI)** live under `AI/skills/programming/javascript/react/` and are exposed via the `.agents/skills/` hub and all multi-AI provider symlinks:

| Skill | Source | Symlink | Purpose |
| :--- | :--- | :--- | :--- |
| **`javascript-gen-next-mui-material-setup`** | [javascript-gen-next-mui-material-setup.md](AI/skills/programming/javascript/react/javascript-gen-next-mui-material-setup.md) | `.agents/skills/javascript-gen-next-mui-material-setup/SKILL.md` | Initializes and maintains Next.js + MUI projects, deletes framework starter boilerplate, installs dependencies, scaffolds `BASE/` structure, and configures global `LanguageProvider` + `ThemeModeProvider` state. |
| **`javascript-gen-next-mui-material-theme`** | [javascript-gen-next-mui-material-theme.md](AI/skills/programming/javascript/react/javascript-gen-next-mui-material-theme.md) | `.agents/skills/javascript-gen-next-mui-material-theme/SKILL.md` | Builds dual `light` and `dark` MUI themes and synchronized `globals.css` variables from Google Stitch designs and `Design/`, synthesizing the opposite mode palette when only one mode is provided. |
| **`javascript-gen-next-mui-material-text`** | [javascript-gen-next-mui-material-text.md](AI/skills/programming/javascript/react/javascript-gen-next-mui-material-text.md) | `.agents/skills/javascript-gen-next-mui-material-text/SKILL.md` | Manages multi-language copy (defaulting to `pt-br` and `en-us`) inside isolated `BASE/core/global/content/index.json` (+ `index.js` `translations` wrapper) and controls image paths in `BASE/core/public/images/`. |
| **`javascript-gen-next-mui-material-templates`** | [javascript-gen-next-mui-material-templates.md](AI/skills/programming/javascript/react/javascript-gen-next-mui-material-templates.md) | `.agents/skills/javascript-gen-next-mui-material-templates/SKILL.md` | Generates reusable, parameterized UI templates (e.g., carousels, navbars, footers) in `BASE/core/templates/` supporting multiple behaviors and dynamic item/card `div` slots. |
| **`javascript-gen-next-mui-material-component`** | [javascript-gen-next-mui-material-component.md](AI/skills/programming/javascript/react/javascript-gen-next-mui-material-component.md) | `.agents/skills/javascript-gen-next-mui-material-component/SKILL.md` | Builds modular page-section components under `BASE/page/components/[[PAGE_NAME]]/[[PART_OF_THE_PAGE]]/index.js` (+ optional `index.module.css`), reusing `BASE/core/templates/` whenever possible. |
| **`javascript-gen-next-mui-material-page`** | [javascript-gen-next-mui-material-page.md](AI/skills/programming/javascript/react/javascript-gen-next-mui-material-page.md) | `.agents/skills/javascript-gen-next-mui-material-page/SKILL.md` | Assembles pages under `BASE/page/[[PAGE_NAME]]/index.js`, imports `content/index.json` (creating a minimal single-entry fallback if missing), and manages core business logic and light/dark theme control. |
| **`javascript-gen-next-mui-material-test`** | [javascript-gen-next-mui-material-test.md](AI/skills/programming/javascript/react/javascript-gen-next-mui-material-test.md) | `.agents/skills/javascript-gen-next-mui-material-test/SKILL.md` | Generates and executes Jest + React Testing Library tests covering screens, `div`/section components, templates, `pt-br`/`en-us` locales, and light/dark themes. |

> [!NOTE]
> **`javascript-front-admin` Stack Discovery**: These skills form the `javascript-gen-next-mui-material-*` stack family orchestrated by [javascript-front-admin.md](AI/agents/javascript-front-admin.md), which inspects installed frontend skill prefixes (e.g., `javascript-gen-react-mui-material`, `javascript-gen-next-mui-material`, `javascript-gen-angular`, `javascript-gen-vue`) and prompts the user in a friendly way to choose their desired stack.

---

## 9. DevOps Skills (`AI/skills/devops/`)

Canonical DevOps skills orchestrated by [devops-admin.md](AI/agents/devops-admin.md) live under `AI/skills/devops/` and are exposed via the `.agents/skills/` hub and all multi-AI provider symlinks:

| Skill | Source | Symlink | Purpose |
| :--- | :--- | :--- | :--- |
| **`setup-devops`** | [setup-devops.md](AI/skills/devops/setup-devops.md) | `.agents/skills/setup-devops/SKILL.md` | Scaffolds standardized DevOps project root files (`DockerFile`, `.dockerignore`, `.gitignore`, `.gitmodules`, TAB-indented `makefile`, `changelog.md`, `docker-bake.hcl`, `docs/`, `README.MD`) plus create-if-not-exists `.github/workflows/gemini-pr-review.yml` and `.github/pull_request_template.md`. |
| **`ci-cd`** | [ci-cd.md](AI/skills/devops/ci-cd.md) | `.agents/skills/ci-cd/SKILL.md` | Ask-first GitHub Actions test workflow generator with entity/stack context discovery, `.github/workflows/` collision/overlap validation, least-privilege `permissions: { contents: read }`, and `concurrency:` cancellation. |
| **`docker`** | [docker.md](AI/skills/devops/docker.md) | `.agents/skills/docker/SKILL.md` | Modular Docker scaffolding under `docker/` with one concern per file (`Dockerfile`, `compose.yaml`, `ingress.yaml`, `volume.yaml`, `network.yaml`, `envs.example`), non-root defaults, `chmod 700` + non-root `chown` pre-creation alerts for host-backed volumes, and placeholder-only env templates. |
| **`kubernetes`** | [kubernetes.md](AI/skills/devops/kubernetes.md) | `.agents/skills/kubernetes/SKILL.md` | Modular Kubernetes manifest generator under `kubernetes/` with one resource per YAML file plus `kustomization.yaml`, non-root `securityContext`, probes, resource limits, least-privilege RBAC/`NetworkPolicy`, and placeholder-only secrets. |
| **`nginx`** | [nginx.md](AI/skills/devops/nginx.md) | `.agents/skills/nginx/SKILL.md` | Interactive Nginx reverse proxy, load balancer, static/SPA server, and Ingress controller manager inside Kubernetes (pinned `ingress-nginx` controller bootstrap or existing-controller `ConfigMap`/`Ingress` tuning with `allow-snippet-annotations` disabled by default, non-root `nginx-unprivileged` workload manifests, `kustomization.yaml`) and outside in Docker (`docker/nginx.yaml` + modular `docker/nginx/nginx.conf`, `conf.d` or `envsubst` templates protected by `NGINX_ENVSUBST_FILTER`, read-only mounts, zero `docker.sock`, and zero `.env` reads). |
| **`kong-api-gateway`** | [kong-api-gateway.md](AI/skills/devops/kong-api-gateway.md) | `.agents/skills/kong-api-gateway/SKILL.md` | Interactive Kong API Gateway manager preferring file-based DB-less declarative mode (`KONG_DATABASE=off` + `kong.yml` via `KONG_DECLARATIVE_CONFIG`) while always questioning the user to confirm the mode (DB-less file recommended vs. Kubernetes KIC CRDs vs. Postgres-backed), covering Kubernetes (1 resource per file, Admin API disabled/loopback-locked, `kustomization.yaml`) and Docker (`docker/kong.yaml` + declarative `docker/kong/kong.yml` with `{vault://env/...}`, `KONG_HEADERS: "off"`, read-only rootfs/mounts, zero `docker.sock`, zero port collision with `docker/ingress.yaml`/`docker/nginx.yaml`, and zero `.env` reads). |
| **`open-telemetry`** | [open-telemetry.md](AI/skills/devops/open-telemetry.md) | `.agents/skills/open-telemetry/SKILL.md` | Interactive OpenTelemetry Collector (traces, metrics, logs) and instrumentation manager preferring declarative `:ro` Collector Gateway (`otel-collector-config.yaml` receiving OTLP `:4317`/`:4318`) while always questioning the user to confirm the operating, deployment, and instrumentation mode (declarative Collector Gateway recommended vs. Agent + Gateway DaemonSet/persistent `file_storage` queue vs. Kubernetes OpenTelemetry Operator CRDs), covering Kubernetes (1 resource per file, non-root `10001:10001`, `memory_limiter` first + `GOMEMLIMIT`, `zpages`/`pprof` disabled with mandatory `NetworkPolicy` & `Ingress` edge-block validation, least-privilege RBAC without `secrets` access, `kustomization.yaml`) and Docker (`docker/open-telemetry.yaml` + modular `docker/open-telemetry/otel-collector-config.yaml`, `${env:VAR}` placeholder secrets, distroless-safe healthchecks without `curl`/`wget`, read-only rootfs/mounts, zero `docker.sock`, zero port collision, and zero `.env` reads). |
| **`prometheus`** | [prometheus.md](AI/skills/devops/prometheus.md) | `.agents/skills/prometheus/SKILL.md` | Interactive Prometheus metrics scraping, service discovery, recording/alerting rules, and optional Alertmanager manager preferring declarative `:ro` file-configured local TSDB (`prometheus.yml` + `rules/*.yml` + `targets/*.yml` `file_sd_configs`) while always questioning the user to confirm the operating, discovery, and storage mode (local TSDB file-configured recommended for single-replica vs. Kubernetes Prometheus Operator CRDs vs. HA/`remote_write`), covering Kubernetes (1 resource per file, non-root `65534:65534`, admin API disabled & lifecycle reload/`pprof`/`:9094` locked down with mandatory `NetworkPolicy` & `Ingress` edge-block validation, least-privilege SD RBAC without `secrets` access, `kustomization.yaml`) and Docker (`docker/prometheus.yaml` + modular `docker/prometheus/*`, `:ro` `*_file` secret mounts instead of unexpanded `${ENV_VAR}`, BusyBox `wget` healthcheck, read-only rootfs/mounts, zero `docker.sock`, zero port collision, and zero `.env` reads). |
| **`grafana-loki`** | [grafana-loki.md](AI/skills/devops/grafana-loki.md) | `.agents/skills/grafana-loki/SKILL.md` | Interactive Grafana Loki log aggregation, TSDB storage, ruler, and OTLP/log ingestion manager preferring declarative `:ro` Single-Binary Monolithic TSDB (`-target=all`, `/etc/loki/loki-config.yaml` + `/etc/loki/rules/*` + local filesystem TSDB `v13`) while always questioning the user to confirm the operating, deployment, storage, and ingestion mode (Single-Binary Monolithic local TSDB recommended for single-replica vs. Simple Scalable `read`/`write`/`backend` + S3-compatible/MinIO object storage vs. Kubernetes Loki Operator CRDs), covering Kubernetes (1 resource per file, non-root `10001:10001`, `allow_structured_metadata: true` & bounded `compactor` retention, admin/delete/ring/debug endpoints & `:9096`/`:7946` locked down with mandatory `NetworkPolicy` & `Ingress` edge-block validation and explicit `auth_enabled` tenancy guard, least-privilege Alloy RBAC without `secrets` access, `kustomization.yaml`) and Docker (`docker/grafana-loki.yaml` + modular `docker/grafana-loki/*`, `-config.expand-env=true` for `${VAR}` placeholder secrets, `-verify-config` healthcheck without `curl`/`wget`, read-only rootfs/mounts, zero `docker.sock`, zero port collision, and zero `.env` reads). |
| **`grafana`** | [grafana.md](AI/skills/devops/grafana.md) | `.agents/skills/grafana/SKILL.md` | Interactive Grafana observability, datasources, dashboards, and Unified Alerting manager preferring declarative `:ro` file provisioning (`/etc/grafana/provisioning/` + `/etc/grafana/dashboards`) while always questioning the user to confirm the operating/persistence mode (declarative file-provisioned SQLite recommended for single-replica vs. PostgreSQL backend for HA vs. Kubernetes Grafana Operator CRDs), covering Kubernetes (1 resource per file, non-root `472:472`, anonymous access, sign-up & profiling disabled with mandatory `NetworkPolicy` & `Ingress` edge-block validation, `kustomization.yaml`) and Docker (`docker/grafana.yaml` + modular `docker/grafana/` config, provisioning & dashboards, read-only rootfs/mounts, zero `docker.sock`, zero port collision, and zero `.env` reads). |
| **`openbao`** | [openbao.md](AI/skills/devops/openbao.md) | `.agents/skills/openbao/SKILL.md` | Interactive OpenBao secrets, encryption, PKI, and access manager preferring declarative file-configured Integrated Raft storage + static/transit auto-unseal (`:ro` `/openbao/config/config.hcl` + `:ro` `/openbao/policies/*.hcl` + `storage "raft"` + `seal "static"` placeholder + optional OpenBao v2.1+ declarative `initialize` bootstrap & stdout HMAC audit) while always questioning the user to confirm the operating, storage, unseal/initialization, and secret-delivery mode (declarative Integrated Raft recommended vs. PostgreSQL backend vs. Kubernetes ESO/CSI/Agent integration vs. Docker-only loopback dev server), covering Kubernetes (1 resource per file, non-root `100:1000`, zero `IPC_LOCK` & zero `disable_mlock`, `system:auth-delegator`-only RBAC with zero K8s `secrets` access, sealed-safe probes, `/v1/sys/*` & `:8201` unexposed externally, `kustomization.yaml`) and Docker (`docker/openbao.yaml` + modular `docker/openbao/*`, native `bao status` healthcheck, `read_only: true`, zero `docker.sock`, zero port collision, and zero `.env` reads). |
| **`rustfs`** | [rustfs.md](AI/skills/devops/rustfs.md) | `.agents/skills/rustfs/SKILL.md` | Interactive RustFS S3-compatible object storage, erasure-coding cluster, and bucket/policy manager preferring declarative Single-Node / Single-Pool Persistent Object Storage (`SNSD`/`SNMD` with pinned `rustfs/rustfs:[[RUSTFS_TAG]]`, `/data` or striped `/data/rustfs{0...3}`, declarative env/policy `ConfigMap`s + placeholder `Secret`) while always questioning the user to confirm the operating, topology, storage, and orchestration mode (declarative Single-Node / Single-Pool recommended vs. Distributed Multi-Node Erasure-Coding `MNMD` `>= 4`-node parity cluster vs. Kubernetes `rustfs.com/v1alpha1` `Tenant` Operator CRDs vs. S3 consumer/backend wiring), covering Kubernetes (1 resource per file, non-root `10001:10001`, `automountServiceAccountToken: false` & zero K8s RBAC, `:9000` S3 API separated from internal-only `:9001` Console, `/health` probes, `kustomization.yaml`) and Docker (`docker/rustfs.yaml` + optional `docker/rustfs/policies/*`, built-in `curl` `/health` healthcheck, `read_only: true` + `tmpfs: ["/tmp", "/logs"]`, zero `rustfsadmin` defaults, zero `docker.sock`, zero port collision, and zero `.env` reads). |
| **`kafka`** | [kafka.md](AI/skills/devops/kafka.md) | `.agents/skills/kafka/SKILL.md` | Interactive Apache Kafka event streaming, KRaft broker/controller cluster, topic/ACL, and ecosystem manager preferring declarative ZooKeeper-free KRaft Single-Node Combined Mode (`process.roles=broker,controller`, pinned `apache/kafka:[[KAFKA_TAG]]` or `apache/kafka-native:[[KAFKA_TAG]]`, `:ro` `/mnt/shared/config/server.properties`, `/var/lib/kafka/data`, deterministic `CLUSTER_ID`, and separated `INTERNAL`/`EXTERNAL`/`CONTROLLER` listeners) while always questioning the user to confirm the operating, topology, consensus/storage, security, and orchestration mode (declarative KRaft Single-Node Combined recommended vs. Distributed Multi-Node HA KRaft Cluster with odd 3-voter quorum & `min.insync.replicas=2` vs. Kubernetes Strimzi `kafka.strimzi.io/v1beta2` `KafkaNodePool`/`Kafka`/`KafkaTopic`/`KafkaUser` Operator CRDs vs. client/observability/companion wiring), covering Kubernetes (1 resource per file, non-root `1000:1000`, `automountServiceAccountToken: false` & zero K8s RBAC, `:ro` `/mnt/shared/config` avoiding `:ro` `/opt/kafka/config`, internal-only `:9093` controller port, `kustomization.yaml`) and Docker (`docker/kafka.yaml` + modular `docker/kafka/*`, built-in `kafka-broker-api-versions.sh` healthcheck, `read_only: true` + `tmpfs` on `/tmp`, `/opt/kafka/config`, and `/opt/kafka/logs`, zero `docker.sock`, zero port collision including Alertmanager `:9093`, and zero `.env` reads). |
| **`apache-iceberg`** | [apache-iceberg.md](AI/skills/devops/apache-iceberg.md) | `.agents/skills/apache-iceberg/SKILL.md` | Interactive Apache Iceberg lakehouse REST catalog, metadata persistence, warehouse storage, and table-maintenance manager preferring declarative Official Apache Iceberg REST Catalog Mode (pinned `apache/iceberg-rest-fixture:[[ICEBERG_TAG]]` on `:8181`, persistent SQLite JDBC at `/var/lib/iceberg` with `replicas: 1` or PostgreSQL JDBC — never silent `:memory:` by default — and `rustfs`/S3 warehouse `s3://[[ICEBERG_WAREHOUSE_BUCKET]]/` via `S3FileIO`) while always questioning the user to confirm the operating, catalog-engine, metadata-backend, warehouse, and orchestration mode (declarative Official Iceberg REST Catalog recommended vs. Enterprise / HA Multi-Replica REST Catalog & Governance with Apache Polaris / Lakekeeper / Project Nessie over PostgreSQL vs. Scheduled Table Maintenance `CronJob` and Spark/Flink Operator CRDs vs. query/streaming engine wiring), covering Kubernetes (1 resource per file, flavor-matched non-root UID/GID `1000`/`10000`/`65532`, `automountServiceAccountToken: false` & zero K8s `secrets` RBAC, `:8181` separated from internal-only `:8182` management, `/v1/config` / `/q/health` / `lakekeeper` healthchecks, `kustomization.yaml`) and Docker (`docker/apache-iceberg.yaml` + modular `docker/apache-iceberg/*`, `read_only: true` + `tmpfs: ["/tmp"]`, flavor-accurate healthcheck, zero weak default credentials, zero `docker.sock`, zero port collision including Nessie `:9000` vs. RustFS, and zero `.env` reads). |
| **`postgres`** | [postgres.md](AI/skills/devops/postgres.md) | `.agents/skills/postgres/SKILL.md` | Interactive PostgreSQL database server, persistent storage (always rooted at `[[PROJECT_ROOT]]/volumes/[[APPLICATION]]` with mandatory `chmod 700` + non-root `chown` pre-creation alerts), replication/HA, connection pooling, backup, and ecosystem wiring manager preferring declarative Single-Instance Persistent PostgreSQL Mode (pinned `postgres:[[POSTGRES_TAG]]`, `:ro` `/etc/postgresql/postgresql.conf` + `/etc/postgresql/pg_hba.conf` with `scram-sha-256` & `--data-checksums`, `PGDATA=/var/lib/postgresql/data/pgdata`, and mandatory persistent volume at `[[PROJECT_ROOT]]/volumes/[[APPLICATION]]`) while always questioning the user to confirm the operating, topology, HA, pooling, and orchestration mode (Single-Instance Persistent recommended vs. High-Availability Primary/Standby Streaming Replication vs. Kubernetes CloudNativePG `postgresql.cnpg.io/v1` `Cluster`/`Pooler`/`ScheduledBackup` CRDs vs. `PgBouncer`/exporter/backup & consumer database wiring), covering Kubernetes (1 resource per file, flavor-matched non-root UID/GID `999`/`70`/`26`, `automountServiceAccountToken: false` & zero K8s `secrets` RBAC, `PersistentVolume` rooted at `[[PROJECT_ROOT]]/volumes/[[APPLICATION]]` with `type: Directory` & `Retain`, `pg_isready` probes, `kustomization.yaml`) and Docker (`docker/postgres.yaml` + modular `docker/postgres/*` + `docker/volume.yaml` bound to `[[PROJECT_ROOT]]/volumes/[[APPLICATION]]`, `read_only: true` + `tmpfs` `/tmp` & `/var/run/postgresql` + `shm_size`, `pg_isready` healthcheck, zero `trust`/`md5` or weak default credentials, zero `docker.sock`, zero port collision, and zero `.env` reads). |
| **`arcade-db`** | [arcade-db.md](AI/skills/devops/arcade-db.md) | `.agents/skills/arcade-db/SKILL.md` | Interactive ArcadeDB multi-model database server (Graph, Document, Key-Value, Search, Time-Series, Vector), persistent storage (always rooted at `[[PROJECT_ROOT]]/volumes/[[APPLICATION]]` with mandatory `chmod 700` + `chown -R 1000:1000` pre-creation alerts), Raft HA cluster, multi-protocol compatibility plugins, backup, and ecosystem wiring manager preferring declarative Single-Instance Persistent Multi-Model ArcadeDB Mode (pinned `arcadedata/arcadedb:[[ARCADEDB_TAG]]` or `-headless`, non-root `1000:1000`, `:ro` seed configs, `/api/v1/ready` probes, and mandatory persistent volume at `[[PROJECT_ROOT]]/volumes/[[APPLICATION]]` with isolated `databases`/`config`/`backups` subpaths) while always questioning the user to confirm the operating, topology, protocol-plugin, HA, and orchestration mode (Single-Instance Persistent recommended vs. High-Availability Distributed Raft Cluster with odd `>= 3`-node quorum under `[[PROJECT_ROOT]]/volumes/[[APPLICATION]]/[[INSTANCE_ID]]` vs. Multi-Protocol Compatibility Plugins `Bolt` `:7687` / `Postgres` `:5432` / `Gremlin` `:8182` / `Redis` `:6379` / `MongoDB` `:27017` / `gRPC` `:50051` vs. `/prometheus` metrics, scheduled backup & consumer wiring), covering Kubernetes (1 resource per file, non-root UID/GID `1000`, `automountServiceAccountToken: false` & zero K8s `secrets` RBAC, `PersistentVolume` rooted at `[[PROJECT_ROOT]]/volumes/[[APPLICATION]]` with `type: Directory` & `Retain`, `/api/v1/ready` probes, `kustomization.yaml`) and Docker (`docker/arcade-db.yaml` + modular `docker/arcade-db/*` + `docker/volume.yaml` bound to `[[PROJECT_ROOT]]/volumes/[[APPLICATION]]`, `read_only: true` + `tmpfs` `/tmp` & `/home/arcadedb/log`, `/api/v1/ready` healthcheck, zero `playwithdata` or weak default credentials, zero `docker.sock`, zero port collision including `:5432` vs. `postgres` and `:8182` vs. `apache-iceberg`, and zero `.env` reads). |
| **`redis`** | [redis.md](AI/skills/devops/redis.md) | `.agents/skills/redis/SKILL.md` | Interactive Redis in-memory data store, cache, message broker/streams, persistent storage (always rooted at `[[PROJECT_ROOT]]/volumes/[[APPLICATION]]` with mandatory `chmod 700` + non-root `chown` pre-creation alerts), Sentinel failover / Redis Cluster HA sharding, ACL security, backup, and ecosystem wiring manager preferring declarative Single-Instance Persistent Redis Mode (pinned `redis:[[REDIS_TAG]]`, `-alpine`, or `redis/redis-stack-server:[[REDIS_STACK_TAG]]`, flavor-matched non-root `999:999`/`999:1000`/`10001:10001`, `:ro` `/usr/local/etc/redis/redis.conf` + `users.acl`, hybrid AOF + RDB at `dir /data/redis`, and mandatory persistent volume at `[[PROJECT_ROOT]]/volumes/[[APPLICATION]]`) while always questioning the user to confirm the operating, topology, durability, HA/sharding, and orchestration mode (Single-Instance Persistent recommended vs. High-Availability Primary/Replica + Redis Sentinel `:26379` odd `>= 3`-quorum failover under `[[PROJECT_ROOT]]/volumes/[[APPLICATION]]/[[INSTANCE_ID]]` vs. Distributed Sharded Redis Cluster `>= 6` nodes under `[[PROJECT_ROOT]]/volumes/[[APPLICATION]]/[[INSTANCE_ID]]` vs. Kubernetes OT-Container-Kit `redis.redis.opstreelabs.in/v1beta2` CRDs, `redis_exporter` `:9121`, scheduled backup & consumer wiring), covering Kubernetes (1 resource per file, flavor-matched non-root UID/GID, `automountServiceAccountToken: false` & zero K8s `secrets` RBAC, `PersistentVolume` rooted at `[[PROJECT_ROOT]]/volumes/[[APPLICATION]]` with `type: Directory` & `Retain`, `REDISCLI_AUTH`-backed `redis-cli ping` probes, `kustomization.yaml`) and Docker (`docker/redis.yaml` + modular `docker/redis/*` + `docker/volume.yaml` bound to `[[PROJECT_ROOT]]/volumes/[[APPLICATION]]`, `read_only: true` + `tmpfs` `/tmp` & `/run`, `REDISCLI_AUTH`-backed `redis-cli ping` healthcheck, zero `nopass` or weak default credentials, zero `docker.sock`, zero port collision including `:6379` vs. `arcade-db` Redis plugin, and zero `.env` reads). |
| **`mysql`** | [mysql.md](AI/skills/devops/mysql.md) | `.agents/skills/mysql/SKILL.md` | Interactive MySQL relational database server, persistent storage (always rooted at `[[PROJECT_ROOT]]/volumes/[[APPLICATION]]` with mandatory `chmod 700` + `chown -R 999:999` pre-creation alerts), InnoDB Cluster/Group Replication HA or GTID Primary/Replica, backup, and ecosystem wiring manager preferring declarative Single-Instance Persistent MySQL Mode (pinned `mysql:[[MYSQL_TAG]]`, `:ro` `/etc/mysql/conf.d/zz-nievo.cnf`, `caching_sha2_password` + least-privilege app user, `datadir=/var/lib/mysql/data`, `replicas: 1`, and mandatory persistent volume at `[[PROJECT_ROOT]]/volumes/[[APPLICATION]]`) while always questioning the user to confirm the operating, topology, HA, backup, and orchestration mode (Single-Instance Persistent recommended vs. InnoDB Cluster/Group Replication odd `>= 3` members with optional MySQL Router `:6446`/`:6447` vs. GTID Primary/Replica vs. Oracle MySQL Operator `mysql.oracle.com/v2` / Percona `pxc.percona.com/v1` CRDs, `mysqld_exporter` `:9104`, scheduled `mysqldump` backup & consumer wiring), covering Kubernetes (1 resource per file, non-root UID/GID `999:999`, `automountServiceAccountToken: false` & zero K8s `secrets` RBAC, `PersistentVolume` rooted at `[[PROJECT_ROOT]]/volumes/[[APPLICATION]]` with `type: Directory` & `Retain`, `MYSQL_PWD`-backed `mysqladmin ping` probes, `kustomization.yaml`) and Docker (`docker/mysql.yaml` + modular `docker/mysql/*` + `docker/volume.yaml` bound to `[[PROJECT_ROOT]]/volumes/[[APPLICATION]]`, `read_only: true` + `tmpfs` `/tmp` & `/var/run/mysqld`, `MYSQL_PWD`-backed healthcheck, zero weak `root`/`password` defaults, zero `docker.sock`, zero port collision, and zero `.env` reads). |
| **`mongo`** | [mongo.md](AI/skills/devops/mongo.md) | `.agents/skills/mongo/SKILL.md` | Interactive MongoDB document database server, persistent storage (always rooted at `[[PROJECT_ROOT]]/volumes/[[APPLICATION]]` with mandatory `chmod 700` + `chown -R 999:999` pre-creation alerts), Replica Set/Sharded Cluster HA, SCRAM-SHA-256 authentication, backup, and ecosystem wiring manager preferring declarative Single-Instance Persistent MongoDB Mode (pinned `mongo:[[MONGO_TAG]]`, `:ro` `/etc/mongod.conf`, `security.authorization: enabled` + `SCRAM-SHA-256`, `storage.dbPath=/data/db/data`, `replicas: 1`, and mandatory persistent volume at `[[PROJECT_ROOT]]/volumes/[[APPLICATION]]`) while always questioning the user to confirm the operating, topology, HA, backup, and orchestration mode (Single-Instance Persistent recommended vs. Replica Set odd `>= 3` voting members with keyFile/x509 internal auth vs. Sharded Cluster `mongos`/config servers/shards vs. MongoDB Community Operator `mongodbcommunity.mongodb.com/v1` CRD, `mongodb_exporter` `:9216`, scheduled `mongodump` backup & consumer wiring), covering Kubernetes (1 resource per file, non-root UID/GID `999:999`, `automountServiceAccountToken: false` & zero K8s `secrets` RBAC, `PersistentVolume` rooted at `[[PROJECT_ROOT]]/volumes/[[APPLICATION]]` with `type: Directory` & `Retain`, authenticated `mongosh` ping probes, `kustomization.yaml`) and Docker (`docker/mongo.yaml` + modular `docker/mongo/*` + `docker/volume.yaml` bound to `[[PROJECT_ROOT]]/volumes/[[APPLICATION]]`, `read_only: true` + `tmpfs` `/tmp` & `/var/log/mongodb`, `mongosh` ping healthcheck, zero `root`/`admin`/`password`/empty defaults, zero `--noauth`, zero `docker.sock`, zero port collision including `:27017` vs. `arcade-db` MongoDB plugin, and zero `.env` reads). |
| **`clickhouse`** | [clickhouse.md](AI/skills/devops/clickhouse.md) | `.agents/skills/clickhouse/SKILL.md` | Interactive ClickHouse columnar OLAP database server, persistent storage (always rooted at `[[PROJECT_ROOT]]/volumes/[[APPLICATION]]` with mandatory `chmod 700` + `chown -R 101:101` pre-creation alerts), ReplicatedMergeTree/ClickHouse Keeper HA, backup, and ecosystem wiring manager preferring declarative Single-Instance Persistent ClickHouse Mode (pinned `clickhouse/clickhouse-server:[[CLICKHOUSE_TAG]]`, `:ro` `config.d/` + `users.d/` with `default` user locked and `password_sha256_hex` + least-privilege app user, `path=/var/lib/clickhouse/data`, `replicas: 1`, and mandatory persistent volume at `[[PROJECT_ROOT]]/volumes/[[APPLICATION]]`) while always questioning the user to confirm the operating, topology, HA, backup, and orchestration mode (Single-Instance Persistent recommended vs. ReplicatedMergeTree with odd `>= 3` ClickHouse nodes and odd `>= 3` ClickHouse Keeper nodes vs. Altinity ClickHouse Operator `clickhouse.altinity.com/v1` / `clickhouse-keeper.altinity.com/v1` CRDs, built-in Prometheus `:9363` + `clickhouse-exporter`, scheduled `clickhouse-backup` or `BACKUP` & consumer wiring), covering Kubernetes (1 resource per file, non-root UID/GID `101:101`, `automountServiceAccountToken: false` & zero K8s `secrets` RBAC, `PersistentVolume` rooted at `[[PROJECT_ROOT]]/volumes/[[APPLICATION]]` with `type: Directory` & `Retain`, `/ping` HTTP or `tcpSocket :9000` probes, `kustomization.yaml`) and Docker (`docker/clickhouse.yaml` + modular `docker/clickhouse/*` + `docker/volume.yaml` bound to `[[PROJECT_ROOT]]/volumes/[[APPLICATION]]`, `read_only: true` + `tmpfs`, HTTP `/ping` healthcheck, zero `default`/empty-password/`clickhouse`/`password` defaults, zero `docker.sock`, zero port collision including `:8123` and `:9000` vs. RustFS S3 `:9000`/MinIO, and zero `.env` reads). |
| **`cert-manager`** | [cert-manager.md](AI/skills/devops/cert-manager.md) | `.agents/skills/cert-manager/SKILL.md` | Interactive `cert-manager` lifecycle and PKI/TLS/mTLS manager inside Kubernetes (pinned controller bootstrap or existing-controller mode, `SelfSigned` -> Root CA -> `CA`/Vault/Venafi/custom `Issuer` & `ClusterIssuer`, `Certificate` or `Ingress` shim, `kustomization.yaml`) and outside in Docker (`docker/cert-manager.yaml` with `step-ca` private CA/ACME + `step-cli` auto-renewer or `openssl`/`cfssl` local CA rotator paired with `volume.yaml`, `ingress.yaml`, and `envs.example`). |
| **`letsencrypt`** | [letsencrypt.md](AI/skills/devops/letsencrypt.md) | `.agents/skills/letsencrypt/SKILL.md` | Interactive Let's Encrypt / ACME TLS manager inside Kubernetes (`cert-manager` `Issuer`/`ClusterIssuer` Staging & Production, `Certificate` or `Ingress` shim, `HTTP-01` & `DNS-01`, `kustomization.yaml`) and outside in Docker (`docker/letsencrypt.yaml` with Certbot auto-renew or native Traefik/Caddy ACME paired with `volume.yaml`, `ingress.yaml`, and `envs.example`). |
| **`terraform`** | [terraform.md](AI/skills/devops/terraform.md) | `.agents/skills/terraform/SKILL.md` | Local-only zero-cloud Terraform & Terragrunt scaffolding (`backend = "local"`, local `kubeconfig` only) with one concern/resource per HCL file under `terraform/modules/` and `terraform/modules/kubernetes/`, root `terragrunt.hcl`, and `terraform/environment/[[ENV]]/terragrunt.hcl`. |
| **`mega-linter`** | [mega-linter.md](AI/skills/devops/mega-linter.md) | `.agents/skills/mega-linter/SKILL.md` | Interactive MegaLinter polyglot code, IaC, and security linter/scanner manager preferring declarative read-only audit mode (`APPLY_FIXES=none`, `:ro` `.mega-linter.yml` + `:ro` `/workspace` + pinned stack flavor + isolated SARIF/JSON/text reports with `FILEIO_REPORTER=false`) while always questioning the user to confirm the operating, execution, flavor, and fix mode (read-only audit recommended vs. Kubernetes `CronJob` vs. Tekton/Argo CRDs vs. controlled Docker-only local auto-fix), covering Kubernetes (1 resource per file, non-root `1000:1000`, `automountServiceAccountToken: false` & zero K8s RBAC, `backoffLimit: 0`, `kustomization.yaml`) and Docker (`docker/mega-linter.yaml` with `profiles: ["lint"]` & `restart: "no"` + modular `docker/mega-linter/*`, `network_mode: "none"` default, `read_only: true`, `healthcheck: { disable: true }`, zero host ports, zero `docker.sock`, mandatory `.env*`/`mcp_secrets.env`/`docker/envs.local` regex exclusion, and zero `.env` reads). |
| **`git-submodules`** | [git-submodules.md](AI/skills/devops/git-submodules.md) | `.agents/skills/git-submodules/SKILL.md` | Interactive Git submodule lifecycle manager with dirty-tree protection, safe `sync`/`update --init`/`pull --ff-only` updates (preserving `Nievo-AI` on `develop`), and collision-checked new submodule creation. |

---

## 10. Agent & Skill Routing Manifests (`manifest/`)

To prevent `nievo-orchestrator` and domain subagents from invoking out-of-scope skills or misrouting tasks across domains, the repository maintains two generic YAML manifests:

| Manifest | Path | Indexed Entries | Core Fields |
| :--- | :--- | :--- | :--- |
| **Agents Manifest** | [manifest/agents/agents.yaml](manifest/agents/agents.yaml) | `agents_index` (all 6 canonical agents) | `id`, `role`, `stage`, `trigger`, `out_of_scope`, `allowed_skills`, `delegates_to`, `path` |
| **Skills Manifest** | [manifest/skills/skills.yaml](manifest/skills/skills.yaml) | `skills_index` (all 56 canonical skills) | `id`, `category`, `trigger`, `out_of_scope`, `target_agent`, `path` |

### How Agents Use the Manifests
- **`nievo-orchestrator`**: Consults **only** `agents.yaml` and `skills.yaml` during triage (never re-reading full `AI/agents/*.md` files) before classifying pipeline scope or delegating via `invoke_subagent`.
- **Specialist Agents (`dotnet-admin`, `javascript-front-admin`, `devops-admin`, `documentation-admin`, `git-admin`)**: Reference `agents.yaml` and `skills.yaml` for per-skill `trigger`/`out_of_scope` boundaries and declare concise out-of-scope handoff targets in `Minimal Reference`.
- **Maintenance Rule**: Whenever a new custom agent or skill is added to `Nievo-AI`, update both `manifest/agents/agents.yaml` and `manifest/skills/skills.yaml` alongside its `.agents/` hub symlink registration (automatically exposed across all multi-AI spokes), use `[[PLACEHOLDER]]` syntax instead of angle-bracket placeholders in instructions and YAML frontmatter, and keep **both skill and agent files** concise (`Frontmatter -> Hard Rules -> Protocol -> Minimal Reference`) without duplicating flowcharts, routing matrices, checklists, or boilerplate templates already maintained in the canonical skills and `manifest/`.
