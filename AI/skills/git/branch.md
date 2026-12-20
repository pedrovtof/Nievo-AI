---
name: git-branch
description: Read-only GitHub MCP (github-official) validation, interactive naming, and local branch creation (git checkout -b) without committing or pushing.
---

# Git Branching Strategy & Creation (`git-branch`)

## Hard Rules
1. **Local Branch Creation Only**: Never run `git add`, `git commit`, `git push`, or GitHub MCP mutations (`create_branch`, `create_or_update_file`, `push_files`, `delete_file`, `create_pull_request`). Creating remotely via MCP `create_branch` risks stranding uncommitted local edits on a protected branch.
2. **Mandatory User Confirmation**: Never run `git checkout -b` before explicit user approval of the proposed branch name. If `nievo-orchestrator` forwards the user's explicit verbatim approval for a compliant branch name and target base previously presented in its plan, honor that pre-approval directly (after verifying compliance, base branch, and zero naming conflict); in all other cases (direct invocation, missing approval, or requested edits), stop and require explicit confirmation.
3. **Preserve Uncommitted Edits & Protected Branches**: Never commit, discard, or reset local edits when branching, and never commit directly to `main`, `staging`, or `develop` (never `git push --force` on shared branches).
4. **Zero `.env` Reads**: Never read `.env*` or `mcp_secrets.env`.

---

## Channels & Capability Mapping (`github-official` via `nievo_ai` MCP Gateway)
*(Check active runtime tool names/aliases e.g. `issue_read` vs `get_issue`.)*
- **Channel 1 (Official GitHub MCP — Read-Only)**: `list_branches` (base branches & duplicate card guard), `issue_read`/`get_issue` & `list_issues` (validate card, infer prefix/summary), `projects` toolset (linked board).
- **Channel 2 (`gh` / Local Git Fallback)**: `git remote get-url origin`, `git ls-remote --heads origin`, `gh repo view --json nameWithOwner,defaultBranchRef`, `gh issue view [[card]] --json number,title,state,labels,url`, `gh api graphql` / `gh project list`.
- **Channel 3 (Offline/Manual)**: Warn pointing to `setup` / `mcp_secrets.env` (never reading secrets), use `git ls-remote`, and ask user for missing context without fabricating metadata.

---

## Naming Convention
Pattern: `[[prefix]]/[board-][card-number-][[short-description]]` (omit `[board-]`/`[card-number-]` if `N/A`; lowercase kebab-case; hyphens only, no spaces/underscores/special chars; `[[short-description]]` under 30 chars).

| Prefix | Usage | Example |
| :--- | :--- | :--- |
| `feature/` | New capabilities | `feature/core-card-14-refresh-token` |
| `fix/` / `bugfix/` | Bug fixes against `develop`/`staging` | `fix/api-card-22-pool-timeout` |
| `hotfix/` | Urgent patches off `main` | `hotfix/sec-card-31-auth-bypass` |
| `docs/` | Docs and diagrams only | `docs/api-checkout-diagrams` |
| `Update/` / `chore/` | AI rules, CI, tooling | `Update/git-branch-skill` |
| `refactor/` | Structural refactor, same behavior | `refactor/user-service-di` |

---

## Execution Protocol
1. **Inspect Local State**:
   ```bash
   git remote get-url origin
   git branch --show-current
   git branch -a
   git status --porcelain
   git diff --stat
   ```
2. **Read-Only Remote Discovery**: Check `list_branches` (`develop`/`staging`/`main` + existing branches) and discover linked board via MCP `projects` or `gh api graphql`/`gh project list` (if 1 board found, store without asking; else `N/A` or ask only if ambiguous).
3. **Gather Context**:
   - **Clean Tree**: Present repo/board and ask **Purpose** and **Card** (or `N/A`).
   - **Uncommitted Edits Exist**: Inspect `git diff` / untracked files directly—do **not** ask from scratch; summarize detected changes + board and ask only if anything should be added and what the **Card** (or `N/A`) is.
   - **Card != `N/A`**: Validate via `issue_read`/`get_issue` (fallback `gh issue view`) and check `list_branches` + `git branch -a` for existing `card-[[n]]` branches (warn & ask to reuse if found).
4. **Propose & Confirm**: Unless `nievo-orchestrator` already forwarded explicit verbatim user approval for the exact compliant `[[prefix]]/...` name and target base branch (verified with no conflict), present the proposed branch name and target base branch and wait for explicit user approval.
5. **Create Local Branch & STOP**:
   - **Clean tree**: `git checkout [[base]] && git pull origin [[base]] && git checkout -b [[approved-branch]]` (`develop` default, `main` for `hotfix/`).
   - **Dirty tree**: Preserve edits untouched! If already on `[[base]]`, run `git checkout -b [[approved-branch]]`; if on an unrelated branch, warn and ask whether to branch from `HEAD` or stash first.
   - **Stop immediately** after `git checkout -b`. *(Later maintenance outside this skill: `git fetch origin develop && git rebase origin/develop`; post-merge `git branch -d [[branch]]` / `git push origin --delete [[branch]]`.)*
