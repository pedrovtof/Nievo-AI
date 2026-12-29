---
name: github-card
description: Interactive Official GitHub MCP (github-official) + gh CLI protocol to ask user permission and create a GitHub Issue card on a Project v2 board when no card is provided.
---

# GitHub Board Card Creation (`github-card`)

## Hard Rules
1. **Existing Card -> Read-Only Only**: If a card/issue number (`#15`/`15`) is already supplied, validate read-only and **never** create a duplicate.
2. **Mandatory Permission Gate**: When no card is provided, inspect context/board, draft title/body, and **explicitly ask permission** before creating any Issue/card. If declined (`"não"`/`"no"`), perform zero remote writes and return `Card = N/A`.
3. **Strict Scope Boundary**: Never run `git checkout -b`, `git add`, `git commit`, `git push`, `create_pull_request`, `create_branch`, `create_or_update_file`, `push_files`, or edit source code / [changelog.md](../../../changelog.md).
4. **Never Fabricate Metadata or Read Secrets**: Never invent IDs/URLs on auth/connectivity failure (output exact error + Markdown draft fallback); never read `.env*` or `mcp_secrets.env`.

---

## Channels & Capability Mapping (`github-official` via `nievo_ai` MCP Gateway)
*(Tool names may be prefixed e.g. `nievo_nievo_ai` or use consolidated/classic aliases; invoke exact active runtime tool names.)*
1. **Channel 1 — Official GitHub MCP**: `issue_read`/`get_issue`, `list_issues`, `issue_write` (`method: "create"`) / `create_issue`, `projects` toolset (when enabled).
2. **Channel 2 — `gh` CLI Fallback/Complement**: `gh api graphql` (`repository.projectsV2`), `gh project list/view/item-list/item-add/item-create`, `gh issue list/create/view`, GraphQL `addProjectV2ItemById`.
3. **Channel 3 — Manual Fallback**: Report auth/scope gap (pointing to [setup.md](../setup/setup.md) or `gh auth refresh -s project`) and print drafted Card Title, Markdown Body, and Board URL in chat.

---

## Execution Protocol

1. **Check Input**: If card supplied -> validate via `issue_read`/`get_issue` (fallback `gh issue view [[card]] --json number,title,url,state,labels,projectItems`) and return metadata.
2. **Resolve Target Board**: From `git remote get-url origin` (`[[owner]]/[[repo]]`), validate passed board (number/title/URL) or discover linked Projects v2:
   ```bash
   gh api graphql -f query='query($owner:String!,$repo:String!){repository(owner:$owner,name:$repo){projectsV2(first:10){nodes{id number title url closed owner{... on User{login}... on Organization{login}}}}}}' -f owner="[[owner]]" -f repo="[[repo]]"
   # Fallback: gh project list --owner "[[owner]]" --format json / gh project view "[[n]]" --owner "[[owner]]" --format json
   ```
   - Single open board -> use it; multiple -> ask user which; none -> ask for board or whether to create Issue without board / return `N/A`.
3. **Inspect Local Context & Duplicate Guard**:
   - Inspect `git status --porcelain`, `git diff --stat`, `git log -n 5 --oneline` (or `origin/$BASE_BRANCH..HEAD`).
   - Check open issues/board items (`list_issues` `state: "open"` or `gh issue list --state open --limit 30 --json number,title,url` + `gh project item-list`); if an exact match exists, ask whether to reuse it.
4. **Draft & Ask Permission**: Present target Board (`[[title]] — #[[number]], [[url]]`), proposed Title, and Body summary; ask explicitly (*"Você não informou um card. Posso criar este card no board `[[board]]` (`#[[number]]`)?"*). Refine if requested; return `Card = N/A` if declined.
5. **Create Issue & Link to Board (After Approval Only)**:
   - Create Issue via `issue_write` (`method: "create"`) / `create_issue` (fallback: `gh issue create --repo "[[owner]]/[[repo]]" --title "..." --body "..."` + `gh issue view [[n]] --json number,url,id,title`). *(Draft-only `gh project item-create` only if explicitly requested, noting drafts have no `#[[number]]`.)*
   - Link to Project v2 via MCP `projects` or `gh project item-add "[[board-number]]" --owner "[[board-owner]]" --url "[[issue-url]]" --format json` (or GraphQL `addProjectV2ItemById`). Set Status column only if requested/unambiguous.
   - **Partial-Success Safety**: If Issue creation succeeds (`#[[n]]`) but board linking fails (e.g., missing `project` scope), report the created `#[[n]]` + URL + exact manual `gh project item-add` command.
6. **Return Handoff**: `card_number`, `card_url`, `board_number`, `board_owner`, `board_url`, `project_item_id`, `title`.

---

## Card Body Template
```markdown
## Contexto / Context
[[Brief summary from local diff and request context.]]

## Escopo / Scope
- [[Deliverable 1]]

## Critérios de Aceite / Acceptance Criteria
- [ ] [[Verification outcome]]
- [ ] [[Tests, docs, and changelog updated]]
```
