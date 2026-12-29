---
name: git-commit
description: Local atomic git commit standard (Conventional Commits / Karma), mandatory changelog.md sync, selective staging, and optional read-only Official GitHub MCP verification.
---

# Git Commit (`git-commit`)

## Hard Rules
1. **Local Staging & Commit Only**: Never run `git pull`, `git push`, or GitHub MCP mutations (`create_or_update_file`, `push_files`, `delete_file`, `create_branch`, `create_pull_request`).
2. **Mandatory `changelog.md` Sync**: Every commit must update [changelog.md](../../../changelog.md) under `### Changelog` and stage it in the same commit.
3. **Conventional Commits / Karma Syntax**: `[[type]]([[scope]]): [[subject]]` — lowercase imperative present-tense subject, no trailing period, <= 72 chars; optional body ("why"/"what") + `BREAKING CHANGE:` + `Card: #N` / `Fixes #N`.
4. **Never Stage or Read Secrets**: Never read or stage `.env*`, `mcp_secrets.env`, caches, or temp files.

---

## Type & Changelog Mapping

| `[[type]]` | Changelog Tag | Meaning |
| :--- | :---: | :--- |
| `feat` | `[NEW]` | New feature |
| `fix` | `[FIX]` | Bug fix |
| `docs` | `[DOC]` | Docs & diagrams |
| `style` / `chore` | `[CHG]` / `[OTHER]` | Formatting / maintenance |
| `refactor` | `[REFACTOR]` | Refactoring, no behavior change |
| `perf` | `[PERF]` | Performance optimization |
| `test` | `[TEST]` | Automated tests |
| `build` / `ci` | `[BUILD]` | Build, deps, CI, AI rules |
| `sec` | `[SEC]` | Security patch |
| `revert` | `[ROLL]` | Revert |

Scopes: `(auth)`, `(api)`, `(users)`, `(database)`, `(worker)`, `(docs)`, `(frontend)`, `(backend)`, `(infra)`.

**`changelog.md` Entry Pattern** (top of `### Changelog`):
```markdown
YYYY-MM-DD - [TYPE] - [GENERAL-DESCRIPTION]

Detalhes:

- [DETAILED-DESCRIPTION] - [AUTHOR] - [DATE (YYYY-MM-DD)] - [CARD-OR-N/A] - [COMMIT-OR-PENDING]
```

---

## Execution Protocol
1. **Inspect & Verify**: Run `git status --short` and `git diff` (confirm tests pass and docs/diagrams are updated if contracts/endpoints/rules changed).
2. **Optional Read-Only MCP Check** (`github-official`, never blocking offline commits): `issue_read`/`get_issue` (fallback `gh issue view`) to confirm card `#N` and `get_me` (fallback `git config user.name`) if `[AUTHOR]` is unset.
3. **Update `changelog.md`**: Insert new entry under `### Changelog` using current `YYYY-MM-DD`.
4. **Stage Selectively & Commit**:
   ```bash
   git add changelog.md [[changed-files]]
   git commit -m "[[type]]([[scope]]): [[subject]]" -m "[[optional body and Card: #N]]"
   ```
