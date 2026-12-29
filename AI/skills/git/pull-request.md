---
name: git-pull-request
description: Pre-PR quality gates, local push, duplicate-PR guard, and PR creation/update/review inspection via Official GitHub MCP (github-official) with gh CLI and Markdown fallbacks.
---

# Git Push & Pull Request (`git-pull-request`)

## Hard Rules
1. **Never Auto-Merge**: Never invoke `merge_pull_request` or `gh pr merge` unless explicitly instructed by the user.
2. **Local Push Only**: Push via `git push -u origin "[[branch]]"` (or `--force-with-lease` on rebased personal topic branches; never `--force` on shared branches, never MCP `push_files` / `create_or_update_file`).
3. **Duplicate PR Guard**: Always run `list_pull_requests` (or `gh pr list`) before `create_pull_request`.
4. **Exact Template Compliance & Zero Secrets**: Match [.github/pull_request_template.md](../../../.github/pull_request_template.md) (all 11 checkboxes). Never fabricate URLs on auth failure and never read `.env*` or `mcp_secrets.env`.

---

## Channels & Capability Mapping (`github-official` via `nievo_ai` MCP Gateway)
*(Check active runtime tool aliases e.g. `issue_read`/`get_issue`, `pull_request_read`/`get_pull_request*`.)*
- **Channel 1 (Official GitHub MCP)**: `list_branches`, `issue_read`/`get_issue`, `projects`, `list_pull_requests`, `create_pull_request`, `update_pull_request`, `pull_request_read` (`get`, `get_files`, `get_reviews`, `get_review_comments`, `get_status`).
- **Channel 2 (`gh` CLI Fallback)**: `gh repo view`, `gh issue view`, `gh api graphql`/`gh project list`, `gh pr list/create/edit/view --comments/checks`.
- **Channel 3 (Manual Fallback)**: Report auth/connectivity gap (pointing to `setup` / `mcp_secrets.env`) and output PR Title + formatted Markdown body in chat.

---

## Execution Protocol

1. **Pre-Push Quality Gate**:
   - Backend/frontend automated tests pass cleanly.
   - Docs/diagrams updated under `Documentation/config/docs/`, HTTP endpoints synced to Postman via [postman.md](../documentation/postman/postman.md) (creation-only), and per-endpoint Locust mass tests generated under `[[SERVICE_FOLDER]]/locust/` via [locust.md](../documentation/locust/locust.md) (creation-only) per [documentation.md](../documentation/documentation.md).
   - [changelog.md](../../../changelog.md) has the `YYYY-MM-DD - [TYPE] - ...` entry; `git status --short` has no temp files, `.env*`, or `mcp_secrets.env`.
2. **Push Branch**: `git push -u origin "[[branch-name]]"` (or delegate sync + `changelog.md` conflict handling to [push-request.md](./push-request.md) first).
3. **Resolve Repo, `$BASE_BRANCH`, Card & Board**: Derive `[[owner]]/[[repo]]`, `$BRANCH`, `$BASE_BRANCH` (`develop` if present, `main` for `hotfix/`, else repo default), validate card (`issue_read`/`get_issue`) and board URL (`projects` MCP or `gh api graphql`/`gh project list`, else `N/A`).
4. **Duplicate PR Guard**: Check `list_pull_requests(owner, repo, head="[[owner]]:[[branch]]", state="open")` (fallback `gh pr list --head "$BRANCH" --state open --json number,url,title`). If open PR exists, report URL and use `update_pull_request` / `gh pr edit` only if refreshing title/body.
5. **Create PR**:
   - Title: `[[type]]([[scope]]): [[summary]] (#[[card]])` *(omit `(#[[card]])` if `N/A`)*.
   - Body: all 4 template sections (`### Contain` with all 11 checkboxes, `### About`, `### Add to document`, `### Details` + `Card : [[board-or-issue-url]]` / optional `Closes #[[card]]`).
   - Execute `create_pull_request` (`draft: false` unless requested) -> fallback `gh pr create` -> fallback Markdown in chat.
6. **Monitor Automated Review ([gemini-pr-review.yml](../../../.github/workflows/gemini-pr-review.yml))**: Inspect SOLID, exceptions, SQL perf, tests/docs feedback via `pull_request_read` (or `gh pr view [[n]] --comments` + `gh pr checks [[n]]`).
