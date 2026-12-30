---
name: inventory
description: Regenerate docs/README.md, the categorized table of delfianto's personal, non-fork, non-archived, non-saas* GitHub repositories. Use when the user asks to update/refresh the repo inventory, add a newly created repo to it, identify a checkout or technology stack, or re-check which repos have Actions workflows.
---

# inventory

Maintains the repository catalog in `docs/README.md`. It groups personal repos into
category tables (Obsidian Plugins, Browser Extensions, Linux Utils, Docker & Self-Hosting,
AI & Agents, Misc), alphabetical within each table. GitHub supplies names, primary languages, descriptions, and
workflow presence. `workspace.json` records curated stacks and known Arch package recipes.
Check manifests and lockfiles when updating this metadata.

## Requirements

- `gh` CLI, authenticated (`gh auth status`).
- Python 3.11+, standard library only.

## Running it from the profile checkout

```bash
python3 .agents/skills/inventory/scripts/build_inventory.py
```

This:

1. Lists the account's source (non-fork), non-archived repos via `gh repo list --source`,
   excluding anything named `saas*`.
2. Looks up each repo's category in `.agents/skills/inventory/categories.json`. Repos not yet
   present get a best-effort guess (keyword/language heuristics) and are **appended** to
   `categories.json` so the guess is stable across runs.
3. Checks CI presence per repo via `GET /repos/{owner}/{repo}/actions/workflows`
   (`total_count > 0`) — run in parallel across repos through `.agents/scripts/batch.py`'s
   `run_batch`, not a sequential loop.
4. Joins the curated workspace metadata and rewrites `docs/README.md`. Workflow lookup failures display as `Unknown`.

If the `github` MCP server is connected, `search_repositories` (e.g. `user:delfianto fork:false
archived:false`) and `actions_list` cover the same lookups interactively — fine for a one-off
"does repo X have CI" question. For the *inventory build itself*, prefer the script: it's what
keeps `categories.json` (the categorization judgment call) persisted and consistent between
runs, which ad hoc tool calls won't do.

## After running

- If stdout lists "New repos auto-categorized", **review those against user intent** before
  treating the output as final — the heuristics are approximate. Edit
  `.agents/skills/inventory/categories.json` by hand to correct a category, then re-run.
- Diff `docs/README.md` before presenting it as done; a repo silently moving categories is a sign
  the heuristics guessed wrong, not that the repo changed.

## Changing the category list or exclusions

- Add/rename/reorder categories by editing the `order` array in `categories.json`.
- The `saas*` exclusion prefix and the account login default live in
  `scripts/build_inventory.py` (`EXCLUDE_PREFIXES`, and `--login` which defaults to the
  `delfianto` account). Pass `--login <user>` to build an inventory for a
  different account, `--output <path>` to write elsewhere.
