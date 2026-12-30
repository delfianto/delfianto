# AGENTS.md

This repo is `delfianto`'s GitHub profile repo, repurposed as a **meta-repo for managing his
personal GitHub repositories** — an inventory of them, canonical build/CI templates for his Rust
binary crates, and a set of harness-agnostic agent skills for day-to-day repo maintenance (CI,
PRs, Renovate, releases, tags). This file is the entry point for any coding agent working here.

## Working from the shared workspace

This file also serves as the entry point when launched from the parent directory containing
the individual repository checkouts. Resolve the profile repo with
`dirname "$(realpath AGENTS.md)"` from either launch directory before changing directories.
Paths to shared files and skill scripts below are relative to that resolved directory.

For each requested target, read [the repository catalog](docs/README.md) from the profile repo to identify
the repository, stack, and Arch package availability. Confirm the actual Git root and read the
target's own AGENTS.md and any more specific instructions before editing files or running checks.
Use that repo's current manifests, lockfiles, workflows, and documented recipes to choose
commands. Scope multi-repo work to the repos the user asked to maintain.

The workspace links `AGENTS.md` and `.agents/skills` to this repo. If skills are missing from
the harness, open `<profile-repo>/.agents/skills/<name>/SKILL.md` using the table below.

## What's here

```
README.md                 GitHub profile blurb
AGENTS.md                 this file
docs/
  README.md               repository catalog with stacks and Arch package availability
  disclaimer.md           AI-assisted code disclaimer
  just.md                 canonical justfile + CI policy across personal Rust binary repos
templates/
  rust/justfile           canonical justfile baseline for Rust binary crates
  rust/ci.yml             canonical GitHub Actions workflow for Rust binary crates
  python/justfile         uv workflow for Python projects
  python/ci.yml           GitHub Actions workflow for uv projects
  web/justfile            package.json workflow for web projects
  web/ci.yml              GitHub Actions workflow for web projects
.agents/
  pyproject.toml          ruff + basedpyright config for everything under .agents/
  mcp_config.json         Antigravity workspace MCP config
  mcp/
    github-mcp-server.sh  GitHub MCP server launcher, token from `gh auth token`
  scripts/
    ghrepo.py             shared stdlib helpers (gh CLI wrapper, repo listing, project-type detection)
    batch.py              shared batch-execution harness for any "do X across every repo" script
  skills/<name>/SKILL.md  one directory per skill, harness-agnostic
opencode.json             OpenCode project config (`mcp.servers.github`)
.mcp.json                 standard `mcpServers` project MCP config
```

## Repo inventory

[The repository catalog](docs/README.md) lists personal GitHub repos owned by `delfianto`.
Regenerate it from the profile checkout with the inventory script.

```bash
python3 .agents/skills/inventory/scripts/build_inventory.py
```

Category assignments are kept in `.agents/skills/inventory/categories.json`. Stacks and Arch
recipe paths are kept in
`.agents/skills/inventory/workspace.json`. Update those inputs using the `inventory` skill.

## Shared Rust binary standards

[docs/just.md](docs/just.md) defines the canonical `justfile` and GitHub Actions CI contract across `delfianto`'s
personal Rust executable crates:

- [templates/rust/justfile](templates/rust/justfile) — baseline template copied into each Rust binary repo as `justfile` (configured
  via per-repo knobs + optional L1 symlink / L2 systemd+D-Bus layers).
- [templates/rust/ci.yml](templates/rust/ci.yml) — canonical `.github/workflows/ci.yml` template matching `docs/just.md` (`just format
  --check-only`, `just lint`, `cargo build --all-targets`, `just test`).

Consult `docs/just.md` before modifying `justfile` recipes or CI steps in any personal Rust binary
repository. For system-wide deployment on Arch Linux, use the repository’s PKGBUILD and the
[arch-release skill](.agents/skills/arch-release/SKILL.md).

## Python and web templates

Use the Python [justfile](templates/python/justfile) and [CI workflow](templates/python/ci.yml)
for uv projects. Use the web [justfile](templates/web/justfile) and
[CI workflow](templates/web/ci.yml) for projects driven by package.json scripts.
Follow the [template setup notes](docs/just.md#python-and-web-templates) to match the target's
lockfile, tooling, and CI. In multi-component repos, keep the existing root orchestration and
use the matching template for a component when it needs its own justfile.

## Skills

Every skill is a self-contained directory under `.agents/skills/` with a `SKILL.md` (YAML
frontmatter + instructions) and, where the logic is non-trivial enough to warrant it, a Python
script under `scripts/`. They are written to be readable and actionable by **any** agent with
shell access — OpenCode, Antigravity, Pi, or a human. Nothing in a `SKILL.md` assumes a specific
harness's tool-calling conventions.

| Skill | Does |
| --- | --- |
| `inventory` | Refresh the repository catalog and workspace metadata |
| `ci-status` | Latest CI run status per repo, one or many, filterable to failed/pending/no-ci |
| `ci-diagnose` | Fetch + trim a failed run's log to the part worth reading |
| `ci-trigger` | Manually kick off a `workflow_dispatch` run |
| `pr-manage` | List/review/merge/close PRs; cross-repo sweep of open Renovate PRs |
| `renovate` | Validate and edit a repo's `renovate.json` |
| `deps` | Bump dependencies, check compatibility and verify builds and tests |
| `release` | Plan and cut a Rust, Python, Obsidian plugin or browser extension release |
| `arch-release` | Build, verify and stage local Arch packages for baseline, v3, v4 and Zen CPUs |
| `tags` | List/create/delete git tags, local and remote |

### Design principles behind the skills

- **MCP first, script second, raw `gh` third.** Where the `github` MCP server (see below) has a
  tool that does the job for a single repo/PR/run, the skill says so by name — no hand-waving
  "use the MCP server for this." A bundled Python script only exists where the task is a
  **multi-repo sweep** (`inventory`, `ci-status`, `pr-manage`'s Renovate sweep) or needs
  **deterministic, reusable logic** that shouldn't be re-derived by hand each time (log
  excerpting in `ci-diagnose`, project-type detection and version-file patching in `release`,
  JSON linting in `renovate`). Simple one-shot actions (`ci-trigger`, `tags`) are
  instructions only.
- **Destructive/shared-state actions are never scripted as one-shot batch operations.** Merging
  PRs, deleting tags, force-pushing, creating releases — a script could technically loop over
  these, but none of them do. Every skill that touches one of these requires user authorization for the shared-state change. `release.py` goes further and defaults to a dry run; nothing
  writes to disk or the network without `--execute`.
- **Python scripts are stdlib-only** and live either at `.agents/scripts/` (shared: `ghrepo.py`,
  `batch.py`) or under a skill's own `scripts/`. They shell out to `gh` (already required,
  already authenticated) rather than reimplementing GitHub's API/auth/pagination by hand. All of
  them pass `ruff check`, `ruff format --check`, and `basedpyright` under `.agents/pyproject.toml`
  — run those three from `.agents/` before considering a script change done:

  ```bash
  cd .agents && ruff check . && ruff format --check . && basedpyright .
  ```
- **Any "for each repo, do X" loop goes through `.agents/scripts/batch.py`'s `run_batch`, not a
  hand-rolled `for` loop.** This isn't a style preference — every hand-rolled version of this
  loop written during this repo's early history had a real bug: zsh not word-splitting an
  unquoted `for r in $repos` (silently ran once with the whole list as one repo name), a `jq
  '.name'` on a 404 response returning the literal string `"null"` which is truthy in bash (every
  repo false-positived as "has the file"), `status` colliding with a zsh builtin variable, and one
  repo's permission error crashing an entire 31-repo sweep. `run_batch` fixes all of these at
  once: it isolates failures per-repo (one repo raising never aborts the rest — captured in that
  repo's `RepoResult.error` instead), runs with bounded concurrency instead of one-repo-at-a-time,
  and returns results in a stable order regardless of completion order. `inventory`, `ci-status`,
  and `pr-manage`'s Renovate sweep all use it; a new script that loops over repos should too.
  `batch.py` also has a small standalone CLI for one-off checks that would otherwise become a
  throwaway shell loop, e.g. `python3 .agents/scripts/batch.py .github/dependabot.yml` to see
  which repos still have a given file.

## MCP servers

`.agents/mcp/github-mcp-server.sh` wraps `ghcr.io/github/github-mcp-server` (Docker) with the
token pulled fresh from `gh auth token` at launch — no token is ever written into a config file
in this repo. If `gh` isn't authenticated, the wrapper exits 1 immediately instead of starting
the server, by design (`gh auth token` failing is the "unauthed" signal).

It's wired into project-scoped configs pointing at the same launcher script:

- **Antigravity** — `.agents/mcp_config.json` (`mcpServers.github`, workspace-scoped config loaded
  automatically by Antigravity CLI and IDE).
- **OpenCode** — `opencode.json` (`mcp.servers.github`, `type: "local"`).
- **Generic MCP** — `.mcp.json` (`mcpServers.github`, standard root config for `.mcp.json`-aware
  clients).

The enabled toolset is `context,repos,issues,pull_requests,actions` (set via `GITHUB_TOOLSETS` in
the wrapper) — enough for everything the skills above need, deliberately not the full tool
surface (no `code_security`, `discussions`, etc).

Tool names actually exposed by this toolset (verified against the running server): `actions_get`,
`actions_list`, `actions_run_trigger`, `get_job_logs`, `get_file_contents`,
`create_or_update_file`, `list_pull_requests`, `pull_request_read`, `pull_request_review_write`,
`merge_pull_request`, `update_pull_request`, `list_tags`, `get_tag`, `search_repositories`, and
others — see individual `SKILL.md` files for which tool applies where.

## Adding a new skill

1. `.agents/skills/<name>/SKILL.md` with `name`/`description` frontmatter — description should
   state concretely when to use it (trigger phrases help).
2. Only add a `scripts/` script if the logic is genuinely multi-step/stateful/multi-repo; a
   single `gh`/`git` command doesn't need one.
3. If it needs the shared helpers, `sys.path.insert(0, str(Path(__file__).resolve().parents[3] /
   "scripts"))` then `from ghrepo import ...` (see any existing skill script for the exact
   pattern — the `parents[3]` index is fixed because every skill script lives at
   `.agents/skills/<name>/scripts/<script>.py`).
4. Run `ruff check . && ruff format --check . && basedpyright .` from `.agents/` before calling
   it done.
5. Keep the canonical skill in `.agents/skills/` so the workspace links expose it to the harness.
