---
name: github-card
description: Standards, specifications, and interactive Official GitHub MCP (github-official) + gh CLI protocol for asking permission and creating a GitHub Issue card on a specified GitHub Project/Board when the user does not provide an existing card.
---

# GitHub Board Card Creation Skill

## 1. Overview, Purpose & Strict Scope Boundary

This skill establishes the standard protocol for resolving a missing GitHub card by **explicitly asking the user for permission** and, when approved, **creating the GitHub Issue and linking it as a card on the passed (or auto-discovered) GitHub Project v2 Board**, aligned with [README.md](../../../../README.md) and [Rules.md](../../../Rules.md).

Its purpose is strictly to ensure every delivery workflow has an accurate card reference (or an explicit `N/A` decision from the user) without ever creating remote issues or board items silently.

### 1.1 Core Conditional Behavior

1. **Existing Card Provided**: If a valid card/issue number was already supplied by the user or caller (e.g., `#15` or `15`), **do NOT create a new card** — validate it read-only and return its metadata.
2. **No Card Provided (Omitted, Empty, or User Has No Card)**: Inspect the local repository context/diff and resolve the target GitHub Project/Board, draft a concise card title and body, and **explicitly ask the user whether it may create a new card on the passed board**.
3. **User Confirms (`"sim"` / `"yes"`)**: Create the GitHub Issue in the repository and link it as a card item on the specified Project v2 board, returning the created `#<number>`, Issue URL, Board URL, and Project Item ID for downstream workflows ([branch.md](./branch.md), [commit.md](./commit.md), [changelog.md](../../../../changelog.md), [push-request.md](./push-request.md), and [pull-request.md](./pull-request.md)).
4. **User Declines (`"não"` / `"no"`)**: Perform **zero** remote writes and return `Card = N/A`.

> [!IMPORTANT]
> **Strict Scope: Card Resolution & Creation Only (No Local Git Mutations, No Changelog Edits, No Secrets Reads)**:
> The `github-card` skill is strictly limited to resolving a target board, asking user permission when no card was provided, creating the Issue + linking it to the board after explicit approval, and returning the resulting card metadata.
> It **must NEVER execute `git checkout -b`, `git add`, `git commit`, `git push`**, nor invoke `create_pull_request`, `create_branch`, `create_or_update_file`, or `push_files`.
> It **must NEVER edit application source code or [changelog.md](../../../../changelog.md)**, and **must NEVER** read standard project `.env` files (`.env`, `.env.local`, `.env.development`, `.env.staging`, `.env.production`, `.env.*`, `mcp_secrets.env`).

---

## 2. GitHub MCP Compatibility & Dual-Channel Integration

When available, `github-card` integrates with the **Official GitHub MCP Server (`github-official`)** bundled in the project-scoped **`nievo_ai` Docker MCP Gateway** (configured via `.agents/plugins/nievo/mcp_config.json` and `mcp_secrets.env` using `github.personal_access_token` — see [setup.md](../setup/setup.md)).

> [!NOTE]
> **Tool Name Versioning**: Official `github/github-mcp-server` tools may appear with consolidated names (`issue_read`, `issue_write`, `list_issues`) or classic aliases (`get_issue`, `create_issue`), and MCP clients may prefix them by server/plugin name (e.g., `nievo_nievo_ai`). Always invoke the exact registered GitHub MCP tool name present in the active runtime.

### 2.1 Channel Priority

1. **Channel 1 — Primary (Official GitHub MCP `github-official`)**: Read-only issue inspection (`issue_read` / `get_issue`, `list_issues`), Issue creation (`issue_write` with `method: "create"` or `create_issue`), and GitHub Projects inspection/linking via the `projects` toolset when enabled.
2. **Channel 2 — Complement & Fallback (GitHub CLI `gh`)**: Resolve User and Organization Projects v2 (`gh api graphql`, `gh project list`, `gh project view`, `gh project item-list`), create Issues (`gh issue create`), inspect Issue node IDs (`gh issue view`), link Issues to boards (`gh project item-add` or GraphQL `addProjectV2ItemById`), and create optional board-only drafts (`gh project item-create`).
3. **Channel 3 — Manual Fallback**: If neither GitHub MCP nor `gh` is available/authenticated, or if the token lacks `project` scope, report the exact connectivity/auth/scope error clearly (pointing to [setup.md](../setup/setup.md) / `mcp_secrets.env` or `gh auth refresh -s project` — **never** read `.env` or `mcp_secrets.env`), never fabricate card numbers or URLs, and render the ready-to-copy Card Title, Markdown Body, and Board URL in chat.

### 2.2 Capability-to-Tool Mapping

| Capability | Official GitHub MCP (`github-official`) | Complement / Fallback (`gh` CLI) | Purpose in `github-card` |
| :--- | :--- | :--- | :--- |
| **Validate/resolve passed board (`owner`, `number`, `id`, `title`, `url`)** | MCP `projects` toolset (when enabled) | `gh api graphql` (`repository.projectsV2`) + `gh project list --owner "<owner>" --format json` + `gh project view "<board-number>" --owner "<owner>" --format json` | Resolve target board metadata for both User and Organization Projects v2. |
| **Check existing open issues/cards (duplicate guard)** | `list_issues` / `issue_read` / `get_issue` | `gh issue list --state open --json number,title,url` and `gh project item-list "<board-number>" --owner "<owner>" --format json` | Validate an already-supplied card or avoid creating duplicate open cards for the same task. |
| **Create repository Issue** | `issue_write` (`method: "create"`) / `create_issue` | `gh issue create --repo "<owner>/<repo>" --title "<title>" --body "<body>"` + `gh issue view <n> --json number,url,id,title` | Create the canonical GitHub Issue backing the board card and capture `#<number>`, URL, and node `id`. |
| **Link Issue to target Project v2 board** | MCP `projects` write tool (when enabled) | `gh project item-add "<board-number>" --owner "<board-owner>" --url "<issue-url>" --format json` or GraphQL `addProjectV2ItemById` | Attach the created Issue as a card item on the passed board. |
| **Optional Draft Issue card (board-only)** | MCP `projects` draft tool (when enabled) | `gh project item-create "<board-number>" --owner "<board-owner>" --title "<title>" --body "<body>" --format json` | **Only** when the user explicitly requests a board-only draft without a repository Issue (draft items have no `#<number>` issue ID). |

---

## 3. Interactive Card Creation Flowchart

```mermaid
flowchart TD
    start(["Start: github-card Invoked"]) --> has_card{"Existing Card Number Provided?"}
    has_card -->|"Yes"| validate_existing["1. Validate Existing Card Read-Only (issue_read / gh issue view)"]
    validate_existing --> return_existing(["End: Return Existing Card Metadata (No Creation)"])

    has_card -->|"No (Card Missing)"| resolve_board["2. Resolve & Validate Passed or Linked Board"]
    resolve_board --> inspect_ctx["3. Inspect Local Diff/Context & Check Duplicate Open Cards"]
    inspect_ctx --> draft["4. Draft Card Title & Markdown Body"]
    draft --> ask_perm[/"5. Present Target Board & Draft; Ask User Permission to Create"/]
    ask_perm --> approved{"User Confirms Creation?"}

    approved -->|"No (Declined)"| return_na(["End: Zero Writes — Return Card = N/A"])
    approved -->|"Adjustments Requested"| refine[/"Refine Title, Body, or Board with User Feedback"/]
    refine --> ask_perm

    approved -->|"Yes (Approved)"| create_issue["6. Create GitHub Issue (issue_write / gh issue create)"]
    create_issue --> link_board["7. Link Issue to Target Project v2 Board (MCP / gh project item-add)"]
    link_board --> link_ok{"Board Link Succeeded?"}
    link_ok -->|"Yes"| return_created(["End: Return Card Number, Issue URL, Board URL & Item ID"])
    link_ok -->|"No (e.g. Missing Scope)"| report_partial["Report Created Issue Number/URL & Exact Manual Board-Link Command"]
    report_partial --> return_created
```

---

## 4. Step-by-Step Execution Protocol

### Step 1: Check Card Input

- If the caller or user already supplied a valid card/issue number (e.g., `#15` or `15`):
  1. Do **not** trigger card creation.
  2. Validate the card read-only via Official GitHub MCP `issue_read` / `get_issue` (fallback: `gh issue view "<card>" --json number,title,url,state,labels,projectItems`).
  3. Return the validated `card_number`, `card_url`, `title`, and board metadata.

### Step 2: Resolve & Validate Target Board

Determine `<owner>` and `<repo>` from `git remote get-url origin` and resolve the target board:

- **When a board was passed by the user or `git-admin`** (board number, title, or URL such as `https://github.com/users/<owner>/projects/<n>` or `https://github.com/orgs/<org>/projects/<n>`):
  Resolve and verify its `id` (GraphQL `PVT_...`), `number`, `title`, `owner`, and `url`.
- **When no board was passed** (standalone invocation):
  Discover linked boards automatically:

```bash
# Discover Projects v2 linked to the repository (supports User and Organization owners)
gh api graphql -f query='
  query($owner: String!, $repo: String!) {
    repository(owner: $owner, name: $repo) {
      projectsV2(first: 10) {
        nodes {
          id
          number
          title
          url
          closed
          owner {
            ... on User { login }
            ... on Organization { login }
          }
        }
      }
    }
  }' -f owner="<owner>" -f repo="<repo>"

# Fallback: list owner-level Projects v2 and inspect a specific board
gh project list --owner "<owner>" --format json
gh project view "<board-number>" --owner "<board-owner>" --format json
```

- **Board Edge Cases**:
  - *Single open linked board resolved*: Use it as the target board.
  - *Multiple open boards exist and none was specified*: Present the detected boards concisely and ask the user which board should receive the card.
  - *No board resolved and none passed*: Inform the user clearly and ask for the target board (number/URL) or whether to create a repository Issue without a board / proceed with `Card = N/A`.

### Step 3: Inspect Context & Check for Duplicate Open Cards

1. Inspect local context without asking the user from scratch:
   ```bash
   git status --porcelain
   git diff --stat
   git log -n 5 --oneline
   ```
   *(Or inspect `git log "origin/$BASE_BRANCH..HEAD" --oneline` when commits already exist ahead of the base branch.)*
2. Check existing open issues and board items read-only to avoid creating duplicate cards:
   - **Primary**: Official GitHub MCP `list_issues` (`owner`, `repo`, `state: "open"`).
   - **Fallback**:
     ```bash
     gh issue list --state open --limit 30 --json number,title,url
     gh project item-list "<board-number>" --owner "<board-owner>" --format json
     ```
   - If a matching open card already exists for the exact same task, show it to the user and ask whether to reuse that existing `#<number>` instead of creating a new one.

### Step 4: Mandatory User Confirmation Gate (Ask Before Creating)

Draft the card **Title** and **Body** using the Section 5 template in the user's language, then present:
- Target **Board** (`<board-title>` — `#<board-number>`, `<board-url>`)
- Proposed **Card Title**
- Concise summary of the **Card Body**

Explicitly ask the user for permission before executing any write operation (example in Portuguese / English matching the conversation language):
- *"Você não informou um card. Posso criar este card no board **`<board-title>` (`#<board-number>`)**?"*
- *"No card was provided. May I create this card on board **`<board-title>` (`#<board-number>`)**?"*

Wait for explicit confirmation:
- If the user asks to adjust the title, description, or target board, refine the draft and ask again.
- If the user declines (`"não"` / `"no"`), execute **zero** remote writes and return `Card = N/A`.

### Step 5: Create Issue & Add Card to Board (Only After Explicit Approval)

1. **Create the Repository Issue**:
   - **Channel 1 (Primary — Official GitHub MCP)**: Call `issue_write` (`method: "create"`, `owner`, `repo`, `title`, `body`) or `create_issue`, then capture the created `number`, `url`, and `id`.
   - **Channel 2 (Fallback — `gh` CLI)**:
     ```bash
     gh issue create --repo "<owner>/<repo>" --title "<card-title>" --body "<card-body>"
     gh issue view "<created-number>" --repo "<owner>/<repo>" --json number,url,id,title
     ```
   - *(Only if the user explicitly requests a board-only Draft Issue without creating a repository Issue, run `gh project item-create "<board-number>" --owner "<board-owner>" --title "<card-title>" --body "<card-body>" --format json`, noting that draft items do not produce a `#<number>` repository issue ID for branch names or commit footers.)*

2. **Link the Issue to the Target Project v2 Board**:
   - **Channel 1 (Primary — Official GitHub MCP)**: Use the MCP `projects` write tool when enabled in the runtime.
   - **Channel 2 (Fallback — `gh` CLI / GraphQL)**:
     ```bash
     gh project item-add "<board-number>" --owner "<board-owner>" --url "<created-issue-url>" --format json
     ```
     Or via GraphQL `addProjectV2ItemById` using the resolved Project `id` and Issue `id`:
     ```bash
     gh api graphql -f query='
       mutation($projectId: ID!, $contentId: ID!) {
         addProjectV2ItemById(input: { projectId: $projectId, contentId: $contentId }) {
           item { id }
         }
       }' -f projectId="<project-id>" -f contentId="<issue-node-id>"
     ```
   - **Optional Status Column Assignment**: Only set a Status column field if the user explicitly requested a column or the board column mapping is unambiguous; never fail or roll back card creation if an optional status update is skipped.
   - **Partial-Success Safety**: If Issue creation succeeds (`#<number>` created) but linking to the Project v2 board fails (for instance, due to a missing `project` token scope), **never** hide or discard the created Issue — clearly report the created Issue `#<number>` + URL alongside the exact `gh project item-add` command so the user can link it manually or refresh token scopes.

### Step 6: Structured Return Handoff

Return the resolved card details clearly to the caller (`git-admin`, `git-branch`, `git-commit`, `git-push-request`, `git-pull-request`) or user:
- `card_number`: `#<number>` (or `N/A` if declined)
- `card_url`: `<created-issue-url>`
- `board_number`: `<board-number>`
- `board_owner`: `<board-owner>`
- `board_url`: `<board-url>`
- `project_item_id`: `<item-id>`
- `title`: `<card-title>`

---

## 5. Card Content Template

Draft the Issue/Card body cleanly in the user's language without AI-internal meta-comments:

```markdown
## Contexto / Context

<Brief summary of the task, problem, or change derived from the local diff and request context.>

## Escopo / Scope

- <Primary change or deliverable 1>
- <Primary change or deliverable 2>

## Critérios de Aceite / Acceptance Criteria

- [ ] <Expected functional or technical verification outcome>
- [ ] <Tests, documentation, and changelog updated as required>
```

---

## 6. Critical Safety Rules

1. **Mandatory Permission Gate**: Never create a GitHub Issue or Project v2 board card when no card was provided without first presenting the target board and drafted card and receiving explicit user approval.
2. **Never Duplicate Provided Cards**: When an existing card number is already provided, validate it read-only and never create a duplicate Issue/card.
3. **Zero Local Git or Changelog Mutations**: Never run `git checkout -b`, `git add`, `git commit`, `git push`, or `create_pull_request`, and never edit source files or [changelog.md](../../../../changelog.md) inside `github-card`.
4. **Never Fabricate IDs or URLs**: If both Official GitHub MCP and `gh` CLI fail authentication/connectivity, output the exact error and provide the drafted card Markdown for manual creation without inventing numbers or URLs.
5. **Preserve Partial Success**: If the Issue is created but board linking fails due to token permissions, always return the created `#<number>` and URL immediately.
6. **Never Read Secrets or `.env` Files**: Never read, inspect, or expose `.env`, `.env.local`, `.env.development`, `.env.staging`, `.env.production`, `.env.*`, or `mcp_secrets.env` (inspect only `mcp_secrets_example.txt` / `.env-example` if checking setup instructions).

---

## 7. Verification Checklist

- [ ] Checked whether an existing card number was already supplied; if supplied, validated read-only without creating a new card.
- [ ] Resolved and validated the target GitHub Project/Board (`owner`, `number`, `id`, `title`, `url`) via Official GitHub MCP and/or `gh` CLI.
- [ ] Inspected local context/diff and checked open issues/board items to prevent duplicate cards.
- [ ] Explicitly asked the user for permission before creating the card on the target board (and returned `Card = N/A` with zero writes if declined).
- [ ] After explicit approval, created the Issue (`issue_write` / `create_issue` or `gh issue create`) and linked it to the target board (`projects` MCP / `gh project item-add` / `addProjectV2ItemById`).
- [ ] Returned `card_number`, `card_url`, `board_number`, `board_owner`, `board_url`, `project_item_id`, and `title` cleanly (or reported partial success / manual Markdown fallback without fabricating URLs).
- [ ] No `git checkout -b`, `git add`, `git commit`, `git push`, `changelog.md` edits, or `.env` / `mcp_secrets.env` reads were performed.
