---
name: git-push-request
description: Remote branch sync (git pull), automatic changelog.md-only conflict resolution, branch diff analysis, GitHub MCP validation, local git push, and PR template Markdown generation.
---

# Git Push Request (`git-push-request`)

## Hard Rules
1. **Local Git Sync & Push Only**: Remote checks/sync/push must run via local CLI (`git ls-remote`, `git pull`, `git push -u origin "$BRANCH"`). Never use `git push --force` on shared branches (`--force-with-lease` only on rebased personal topic branches), and **never** replace `git push` with MCP `push_files` / `create_or_update_file`.
2. **Conflict Policy**: Auto-resolve conflicts **exclusively** when `changelog.md` is the only conflicted file (`UU changelog.md`), preserving **all** entries from both branches. If **any** other file conflicts, **STOP immediately** and instruct the user to resolve manually.
3. **Never Read Secrets**: Never read `.env*` or `mcp_secrets.env`.

---

## Channels & Capability Mapping (`github-official` via `nievo_ai` MCP Gateway)
- **GitHub MCP**: `list_branches`, `issue_read`/`get_issue`, `projects` toolset (board URL), `list_pull_requests`, `update_pull_request` (or hand off creation to [pull-request.md](./pull-request.md)).
- **`gh` / Local Fallback**: `git ls-remote --heads origin "$BRANCH"`, `gh repo view`, `gh issue view`, `gh api graphql`/`gh project list`, `gh pr list/edit`.

---

## Execution Protocol

1. **Check Remote & Pull**:
   ```bash
   BRANCH=$(git branch --show-current)
   git remote get-url origin
   if git ls-remote --exit-code --heads origin "$BRANCH" >/dev/null 2>&1; then
     git pull origin "$BRANCH"
   fi
   ```
   *(Skip `git pull` on first push if no remote branch exists yet.)*
2. **Handle Conflicts (`git status --porcelain`)**:
   - **Only `changelog.md`**: Keep **both** sets of entries under `### Changelog` chronologically, remove `<<<<<<<`/`=======`/`>>>>>>>` markers, then `git add changelog.md && git commit -m "chore(changelog): resolve merge conflicts preserving all entries"`.
   - **Any other file**: **STOP**, list conflicted files, wait for user manual resolution.
3. **Inspect Delta & MCP Metadata**:
   - Resolve `$BASE_BRANCH` (`develop` if present, else repo default; `main` for `hotfix/`), run `git log "origin/$BASE_BRANCH..HEAD" --oneline` and `git diff "origin/$BASE_BRANCH...HEAD" --stat --name-status`.
   - Validate card (`issue_read`/`get_issue` or `gh issue view`) and board URL (`projects` MCP or `gh api graphql`/`gh project list`, or `N/A`).
4. **Assemble [.github/pull_request_template.md](../../../.github/pull_request_template.md)**:
   - `### Contain`: Check `[x]` matching categories from all 11 checkboxes (`Features`, `Bugfix`, `Change`, `Documentation`, `Test`, `Refactor`, `Performance`, `Security`, `Breaking change`, `Rollback`, `Other`).
   - `### About`: 2–4 line technical summary.
   - `### Add to document`: `[x] Yes` if `Documentation/` or `AI/` diagrams/docs changed, else `[x] No`.
   - `### Details`: `- Add ...`, `- Update ...`, `- Remove ...` + `Card : [[board-or-issue-url]]` (or `N/A`).
5. **Push Locally**: `git push -u origin "$BRANCH"`.
6. **Check Existing PR & Render Output**:
   - Check `list_pull_requests` (`head: "[[owner]]:[[branch]]"`, `state: "open"`, fallback `gh pr list`).
   - If open PR exists: report URL (and update via `update_pull_request`/`gh pr edit` if needed).
   - If no open PR exists and PR creation is requested: hand off assembled title + body to [pull-request.md](./pull-request.md).
   - Always print the filled PR Markdown block in chat.
