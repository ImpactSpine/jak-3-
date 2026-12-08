# Jak 3 mod-base migration plan

## Decision

Use a Jak 3-specific modding fork as the packaging reference, not the Jak 1-only templates previously inspected. The strongest verified reference found on 2026-12-08 is `whozghiar/jak3-multiplayer`, a complete Jak 3 OpenGOAL mod repository created from `whozghiar/jak-project`.

Reference repository: https://github.com/whozghiar/jak3-multiplayer

This is a read-only reference. Do not copy its multiplayer code, proprietary game assets, compiled outputs, or author-specific content into Forgotten Frontier.

## Verified Launcher distribution contract

The reference repository provides:
- Root `index.json` with `schemaVersion`, `sourceName`, `lastUpdated`, and `mods`.
- A normal installable mod entry with `supportedGames: ["jak3"]`, version records, release URLs and SHA-256 checksums.
- GitHub Releases containing platform ZIPs, `index.json`, and `SHA256SUMS.txt`.
- A manual GitHub Actions release workflow at `.github/workflows/release.yml`.
- The release workflow compiles the OpenGOAL runtime/compiler/extractor for Windows and Linux, then packages the executables plus `data/goal_src`, `data/decompiler/config`, `data/game/assets`, renderer shaders, and `data/custom_assets`.
- The release workflow is owner-restricted and must be manually dispatched with a version tag. Do not assume a fork's release workflow can be run by an outside contributor.

The Launcher's installed mod is a self-contained OpenGOAL project distribution. The user's own game ISO supplies game data through the Launcher/extractor; the mod release must not redistribute retail game data.

## Forgotten Frontier migration target

The current repository is a focused level prototype, not a full OpenGOAL source checkout. Migration must therefore happen in a full Jak 3 mod-base fork/worktree, preserving this repository as the source of original level content and tooling.

Expected integration points in the full Jak 3 tree:
- `goal_src/jak3/game.gp`: add the custom-level build target and DGO registration.
- `goal_src/jak3/engine/level/level-info.gc`: register the unique level info and index.
- `custom_assets/jak3/levels/frontier/frontier.jsonc`: descriptor.
- `custom_assets/jak3/levels/frontier/frontier.gd`: DGO descriptor.
- `custom_assets/jak3/levels/frontier/frontier.glb`: original blockout.
- `goal_src/jak3/levels/frontier/`: level-specific GOAL sources, if required.

Do not copy the prototype's generated or patched `game.gp`/`level-info.gc` over a newer mod base. Apply the guarded insertion helper against the exact target revision, then inspect the diff.

## Build and release sequence

1. Pin a Jak 3 mod-base commit and record its upstream parent/revision.
2. Integrate only original Forgotten Frontier source and assets.
3. Run source-level preflight and Python/asset tests.
4. Run the OpenGOAL compile checks against the target Jak 3 ISO/toolchain.
5. Build the level object and `FRONTIER.DGO`; resolve builder/linker failures.
6. Have the user cold-boot the mod from a separate Launcher installation and verify spawn, geometry, collision and camera.
7. Only after those checks pass, configure the release workflow and catalog entry.
8. Build and publish the Windows ZIP (Linux can be added later), checksums and version metadata.
9. Install from the Mod Source in the user's Launcher and verify the dedicated mod landing page, play/version controls, and independent save/install directories.

## Constraints

- Never modify the user's vanilla Jak 3 install.
- Never commit ISO files, extracted retail assets, proprietary game archives or user saves.
- Never publish an installable catalog version with a placeholder or untested archive URL.
- Do not copy third-party mod features into this project.
- Do not dispatch an owner-only release workflow from another person's repository.
- This migration plan is not evidence that Forgotten Frontier has compiled or run in-game.