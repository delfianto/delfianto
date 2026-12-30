---
name: arch-release
description: Prepare, build, validate, and optionally publish local Arch Linux package releases from a PKGBUILD with CachyOS-style x86_64, x86_64_v3, x86_64_v4, and Zen 4/5 variants.
---

# Build Arch package releases locally

Read the target checkout's instructions, release workflows, existing `PKGBUILD` and
`.SRCINFO` if tracked. Use the existing package names (including split packages), numbering,
tag format, dependencies, and install hooks. Run the repo's safe build and test gates first.
Use `release` for version planning and notes. Coordinate with any tag-triggered publisher
before pushing a tag.

## Build matrix

| Profile | C/C++ `-march` and Rust `-C target-cpu=` | Package architecture |
| --- | --- | --- |
| Baseline | `x86-64` | `x86_64` |
| Generic v3 | `x86-64-v3` | `x86_64_v3` |
| Generic v4 | `x86-64-v4` | `x86_64_v4` |
| Zen 4 and Zen 5 | `znver4` | `x86_64_v4` |
| Dedicated Zen 5, when requested | `znver5` | `x86_64_v4` |

CachyOS uses a shared Zen 4/5 tier and stores it under `cachyos-znver4` with v4 package
architecture. Keep generic v4 and Zen output in separate directories. GitHub release assets
share a single filename namespace, so keep the standard filenames for baseline and generic
tiers and use an explicit upload filename such as
`<pkgname>-<pkgver>-<pkgrel>-znver4-x86_64_v4.pkg.tar.zst` for the Zen variant.
Match any existing download convention and keep the internal architecture untouched.
For a truly architecture-independent package, build one `any` package.

## Build and verify

1. Freeze the release source at the intended commit. Update `pkgver` and reset `pkgrel` on a
   new upstream version, or bump `pkgrel` for a packaging-only revision. Verify the source
   and checksums. If the recipe downloads an asset from the release being prepared, stage the
   same source filename and exact bytes locally and build against those bytes. Verify that
   the published source URL will serve the staged bytes. Regenerate tracked `.SRCINFO` with
   `makepkg --printsrcinfo` using the canonical recipe.
2. Use a clean local Arch/CachyOS build environment with the intended runtime library floor.
   Prefer an existing project chroot or container. Make an isolated build directory and
   output directory per profile. On makepkg versions supporting `PACKAGECARCH`, set it to
   the package architecture in the table while keeping build `CARCH=x86_64` and the
   ordinary x86_64 compiler target triple. Use a complete per-profile config with
   `makepkg --config <config>` or the corresponding chroot config mechanism. Check
   `makepkg --packagelist` and the final metadata. If the packaging tool cannot produce
   the requested architecture, use a compatible local CachyOS toolchain.
3. Set explicit ISA flags for each compiler used, including native dependencies built from
   source. Start with the project's release profile and enable compatible optimizations
   such as `-O3` and LTO when supported by that package. Check compiler support for the chosen
   CPU, then inspect verbose build commands. Many local recipes unset `CFLAGS`, `CXXFLAGS`,
   `LDFLAGS`, and `RUSTFLAGS` or set their own output paths. Adjust the build recipe to
   carry the selected settings through, and verify Cargo config, CMake settings, bundled
   libraries, and caches for overrides. Avoid `native` flags for artifacts meant for other
   machines. Use baseline-compatible dependencies for the baseline build.
4. Build as an unprivileged user with source verification and package checks enabled. Inspect
   each archive's file list, `.PKGINFO` (name, version, architecture and runtime dependencies),
   and `.BUILDINFO`. Run install and smoke checks in a disposable environment with matching
   CPU capabilities and pacman architecture configuration. A chroot alone uses the host CPU.
   When the supported CPU or runtime is unavailable, record which checks are pending.
   Record compiler versions and profiles, and checksum the final upload filenames.
   Stock Arch clients generally need the baseline artifact unless configured for an optimized
   package architecture.
5. Publish only within the requested scope. Before uploading, compare the complete verified
   asset list with the release plan and check for existing tags/releases and filename collisions.
   Use a draft release when appropriate and verify its tag, source asset and binary assets
   before publishing. Report the tested profiles and any blocked variants.

References: [CachyOS optimized repositories](https://wiki.cachyos.org/features/optimized_repos/),
[Zen package filenames](https://cdn.cachyos.org/repo/x86_64_v4/cachyos-znver4/),
[makepkg manual](https://man.archlinux.org/man/makepkg.8).
