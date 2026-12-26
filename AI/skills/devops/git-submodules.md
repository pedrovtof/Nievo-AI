---
name: git-submodules
description: "Interactive Git submodule lifecycle manager: inspects .gitmodules and submodule status, safely keeps existing submodules synced and fast-forwarded to their tracked branches without discarding local changes, and interactively adds new submodules from user input."
---

# Git Submodules Manager (`git-submodules`)

## Hard Rules

1. **Read-Only Pre-Flight & Dirty-Tree Guard**: Inspect `.gitmodules`, `git submodule status --recursive`, and per-submodule `git status --porcelain` before mutating. Never run destructive commands (`git reset --hard`, `git checkout -- .`, `git clean -fd`, `git submodule update --force`). Skip and report dirty or diverged submodules, then ask how to proceed.
2. **Safe Sync, Init & Fast-Forward Updates**: Sync URLs (`git submodule sync --recursive`), init missing submodules (`git submodule update --init --recursive`), and fast-forward clean submodules to their `.gitmodules` tracked `branch` (`fetch` + `checkout` + `pull --ff-only`). Never switch `Nievo-AI` off `develop`.
3. **Interactive New Submodule Creation & Collision Checks**: Confirm `[[SUBMODULE_URL]]`, `[[SUBMODULE_PATH]]`, `[[SUBMODULE_BRANCH]]`, and optional `[[SUBMODULE_NAME]]` (defaults to `[[SUBMODULE_PATH]]`); verify zero path/name collisions on disk, in `.gitmodules`, or in the Git index before `git submodule add`.
4. **Credential-Free `.gitmodules` & Zero `.env` Reads**: Never embed PATs, tokens, or passwords (`user:token@`) in submodule URLs; never read, print, or edit `.env`, `.env.*`, or `mcp_secrets.env`.
5. **No Parent Commits, Pushes, or PRs**: Leave `.gitmodules` and gitlink updates in the parent working tree/index for review; delegate commits, pushes, and PRs to `git-admin`.

---

## Execution Protocol

1. **Pre-Flight Inspection**: Verify `git rev-parse --show-toplevel`, inspect `.gitmodules` (`git config -f .gitmodules --list`) and `git submodule status --recursive`, and for each initialized submodule check:
   - `git config -f .gitmodules --get "submodule.[[SUBMODULE_NAME]].branch"`
   - `git -C "[[SUBMODULE_PATH]]" branch --show-current` and `git -C "[[SUBMODULE_PATH]]" rev-parse --short HEAD`
   - `git -C "[[SUBMODULE_PATH]]" status --porcelain`
   Present a concise status table (`name`, `path`, `url`, `tracked_branch`, `current_branch/HEAD`, `init_state`, `dirty/clean`), flagging `Nievo-AI` if not tracking/sitting on `develop`.

2. **Interactive Confirmation Gate**: Confirm action (`update all`, `update specific`, `add new`, or `update + add`), missing `.gitmodules` `branch` entries (`develop` mandatory for `Nievo-AI`), skipping dirty/diverged submodules, and new submodule inputs when adding. Stop cleanly if cancelled.

3. **Keep Existing Submodules Updated** *(skip if adding only)*:
   - Sync and initialize without `--force`: `git submodule sync --recursive && git submodule update --init --recursive`.
   - For each clean, in-scope submodule:
     - Write confirmed missing branch: `git config -f .gitmodules "submodule.[[SUBMODULE_NAME]].branch" "[[SUBMODULE_BRANCH]]"` (enforce `develop` for `Nievo-AI`).
     - Re-verify empty `git -C "[[SUBMODULE_PATH]]" status --porcelain` (skip and report if dirty).
     - Fetch, checkout, and fast-forward only:
       ```bash
       git -C "[[SUBMODULE_PATH]]" fetch origin "[[SUBMODULE_BRANCH]]"
       git -C "[[SUBMODULE_PATH]]" checkout "[[SUBMODULE_BRANCH]]" || git -C "[[SUBMODULE_PATH]]" checkout -b "[[SUBMODULE_BRANCH]]" "origin/[[SUBMODULE_BRANCH]]"
       git -C "[[SUBMODULE_PATH]]" pull --ff-only origin "[[SUBMODULE_BRANCH]]"
       ```
     - On non-FF divergence, inspect `git -C "[[SUBMODULE_PATH]]" rev-list --left-right --count "HEAD...origin/[[SUBMODULE_BRANCH]]"`, report ahead/behind counts, and leave untouched.
     - Update nested submodules if present: `git -C "[[SUBMODULE_PATH]]" submodule update --init --recursive`.

4. **Add New Submodule** *(when requested)*:
   - Reject URLs containing credentials; verify zero collisions (`test ! -e "[[SUBMODULE_PATH]]"`, `git config -f .gitmodules --list`, `git ls-files --stage "[[SUBMODULE_PATH]]"`).
   - Run `git submodule add -b "[[SUBMODULE_BRANCH]]" --name "[[SUBMODULE_NAME]]" "[[SUBMODULE_URL]]" "[[SUBMODULE_PATH]]"` (omit `--name` when equal to `[[SUBMODULE_PATH]]`), then `git -C "[[SUBMODULE_PATH]]" submodule update --init --recursive` if nested submodules exist.

5. **Verification & Handoff**: Run `git submodule status --recursive`, `git config -f .gitmodules --list`, and `git status --short`; verify credential-free `.gitmodules` and `Nievo-AI` on `develop`; report updated SHAs/branches, skipped dirty/diverged submodules, added submodules, and zero parent commits/pushes/PRs (`git-admin` handoff).
