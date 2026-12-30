---
name: deps
description: Bump dependencies or review dependency-update PRs in delfianto repositories, check runtime and API compatibility, regenerate locks, and verify builds and tests. Use renovate for bot configuration.
---

# Maintain dependencies

1. Match the requested project to the inventory and open the checkout's AGENTS.md, manifests,
   lockfiles, toolchain pins, and CI workflows. In a monorepo, identify each affected component
   and its lockfile. Check git status and preserve unrelated local work.
2. Check candidate releases and migration notes against the supported compiler/runtime versions,
   peer dependencies, features, SDKs, and deployment images. A successful lockfile resolution
   only establishes that the solver found a graph. Keep major migrations and toolchain bumps
   separate when practical. For bot PRs, verify the actual PR head SHA and CI status before
   making a merge decision.
3. Use the manager selected by the repo. For Rust, update the intended lock entry with
   `cargo update -p <crate>` and edit the manifest if the allowed range changes. For uv, edit
   constraints when needed and use `uv lock --upgrade-package <package>`. For Bun/npm/pnpm,
   use the repo's normal update command and check peer and engine warnings. For image and
   GitHub Actions updates, follow the existing tag or digest/SHA pinning convention. Review the
   full manifest and lock diff for unexpected transitive changes.
4. Reinstall or build from the committed lockfile format and run the repo's actual CI gates
   locally. Use `cargo build --locked` and the project's safe test recipe for Rust,
   `uv sync --locked` for uv, or the frozen install command for the JS manager
   (e.g. `bun install --frozen-lockfile` or `npm ci`). Include configured lint, type checks,
   release builds and packaging checks where the dependency affects them. Check supported
   feature sets and subprojects that consume the changed dependency.
5. Use test services and temporary configuration for integration checks. If a check fails,
   determine whether the target's unmodified revision fails the same check before attributing
   it to the bump. Report versions, commands and results, CI status, and any skipped checks or
   blocked upgrades. Use `pr-manage` for requested PR operations and `arch-release` when the
   requested deliverable is a local optimized Arch package release.
