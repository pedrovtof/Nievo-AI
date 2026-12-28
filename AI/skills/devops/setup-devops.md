---
name: setup-devops
description: "Interactive DevOps project root bootstrap: scaffolds DockerFile, .dockerignore, .gitignore, .gitmodules, makefile (with GITHUB_SA, PYTHONPATH, PREFIX_PROJECT_NAME, find.functions, and help), changelog.md, docker-bake.hcl, docs/, README.MD, plus .github/workflows/gemini-pr-review.yml and .github/pull_request_template.md (if not exists)."
---

# DevOps Project Root Setup (`setup-devops`)

## Hard Rules

1. **Inspect & Confirm First**: Read-only inspect the repo root (`git rev-parse --show-toplevel`, `git rev-parse HEAD`) for all 11 items plus case variants (`Dockerfile`/`DockerFile`, `Makefile`/`makefile`, `README.md`/`README.MD`, `CHANGELOG.md`/`changelog.md`). Present a concise `present` vs. `missing` (+ case variants) table and confirm `[[PREFIX_PROJECT_NAME]]` (default: `xxx`), create-missing vs. non-destructive merge, and canonical filename retention before writing. Never silently overwrite existing non-empty files.
2. **Mandatory 11-Item Root Layout**: Ensure `DockerFile`, `.dockerignore`, `.gitignore`, `.gitmodules`, `makefile`, `changelog.md`, `docker-bake.hcl`, `docs/`, `README.MD`, `.github/workflows/gemini-pr-review.yml`, and `.github/pull_request_template.md` exist at the project root. The two `.github/` files are strictly **create-if-not-exists** — never overwrite them if already present.
3. **Mandatory `makefile` Baseline (Real TAB Indentation)**: Whenever `makefile` is created or merged, it MUST include (preserving existing custom targets when merging; recipe lines MUST use real TAB characters, never spaces):

```makefile
GITHUB_SA := $(shell git rev-parse HEAD)
PYTHONPATH=.
PREFIX_PROJECT_NAME = [[PREFIX_PROJECT_NAME]]


define find.functions
	@fgrep -h "##" $(MAKEFILE_LIST) | fgrep -v fgrep | sed -e 's/\\$$//' | sed -e 's/##//'
endef

help:
	@echo 'The following commands can be used.'
	@echo ''
	$(call find.functions)
```

4. **Zero `.env` Reads & `.gitignore` Guard**: Never read, print, or edit `.env`, `.env.*`, or `mcp_secrets.env`. Ensure `.gitignore` ignores `.env`, `.env.*`, `mcp_secrets.env`, and `volumes/` (so local persistent volume data under `[[PROJECT_ROOT]]/volumes/[[APPLICATION]]` is never tracked) while preserving templates (`!.env.example`, `!.env-example`, `!env-example.txt`, `!mcp_secrets_example.txt`).
5. **No Git Commits or Image Builds**: Scope is strictly scaffolding and local verification; leave commits/PRs to `git-admin` and stack specialization to dedicated skills.

---

## Execution Protocol

1. **Pre-Flight & Confirmation Gate**: Execute Hard Rule 1 using non-secret stack hints (only for ignore/comment defaults).
2. **Scaffold / Merge Root Items** *(create missing or non-destructively merge approved entries)*:
   - **`DockerFile`**: Starter template with comment placeholders (`[[BASE_IMAGE]]`, `[[WORKDIR]]`, build, entrypoint).
   - **`.dockerignore`**: Ignore `.git`, `.gitignore`, `.env`, `.env.*`, `mcp_secrets.env`, `volumes/`, `docs/`, `*.md`, and build/cache artifacts (allowing example templates if needed).
   - **`.gitignore`**: Enforce Hard Rule 4 exclusions (`volumes/`, `.env`, `.env.*`, `mcp_secrets.env`) and `!` template exceptions.
   - **`.gitmodules`**: Empty file or comment placeholder if no submodules exist; never remove existing submodule entries.
   - **`makefile`**: Baseline from Hard Rule 3 with real TAB indentation and confirmed `[[PREFIX_PROJECT_NAME]]` (default: `xxx`). Whenever adding or scaffolding volume-bootstrap helper targets for local persistent directories (`volumes/[[APPLICATION]]`), alert and enforce pre-creation with restricted permissions (`mkdir -p` + `chmod 700` + container non-root `chown [[UID]]:[[GID]]`) before starting containers.
   - **`changelog.md`**: Standard `# Changelog` / `### Changelog` header if missing.
   - **`docker-bake.hcl`**: Minimal Buildx Bake skeleton (`group "default"` + starter target with `dockerfile = "DockerFile"` and `tags = ["[[PREFIX_PROJECT_NAME]]:latest"]`).
   - **`docs/`**: Create directory containing `.gitkeep` (or confirmed `index.md`).
   - **`README.MD`**: Minimal project overview referencing `[[PREFIX_PROJECT_NAME]]`, `make help`, `docker-bake.hcl`, `docs/`, and a setup alert to pre-create local persistent directories (`volumes/[[APPLICATION]]`) with `chmod 700` and non-root `chown [[UID]]:[[GID]]` before running containers.
   - **`.github/workflows/gemini-pr-review.yml`** *(create only if not exists — `mkdir -p .github/workflows`; remind user to configure `GEMINI_API_KEY` secret in GitHub Actions settings)*:

```yaml
name: Gemini PR Review
on: [pull_request]

jobs:
  review:
    runs-on: ubuntu-latest
    permissions:
      contents: read
      pull-requests: write
    steps:
      - name: Checkout do código
        uses: actions/checkout@v4

      - name: Code Review com Gemini
        uses: sshnaidm/gemini-code-review-action@v2
        with:
          gemini-key: ${{ secrets.GEMINI_API_KEY }}
          model: "gemini-2.5-flash"
          prompt: |
            Você é um engenheiro de software sênior. Revise este PR com foco em:
            - Aplicação de princípios SOLID, ciclo de vida e injeção de dependência.
            - Security issues
            - Performance optimizations
            - Best practices
            - Tratamento de exceções e otimização de consultas.
            - Forneça trechos de código com a correção quando necessário.
            - Responda sempre em português do Brasil.
            - Seja conciso e direto ao ponto, evitando respostas longas.
```

   - **`.github/pull_request_template.md`** *(create only if not exists — `mkdir -p .github`)*:

```markdown
### Contain

- [ ] Features
- [ ] Bugfix
- [ ] Change
- [ ] Documentation
- [ ] Test
- [ ] Refactor
- [ ] Performance
- [ ] Security
- [ ] Breaking change
- [ ] Rollback
- [ ] Other

### About

Add a resume...

### Add to document

- [ ] Yes
- [ ] No

### Details

- Add ...
- Update ...
- Remove ...
- Other ...
```

3. **Verification**: Verify all 11 items exist at root, run `make -f makefile help` (confirming real TAB indentation), run `git check-ignore -v .env mcp_secrets.env` (must exit `0`), and report created/merged/preserved items with zero commits, pushes, or Docker builds executed.
