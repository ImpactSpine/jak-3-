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
## Reference study: Jak 4 Story Mode / The Eco Legacy (2026-12-08)

Repository inspected: https://github.com/FUNKI-DELIRE-LEON-GAGIN/Jak-4-Story-Mode

### What is verified from the public repository

- Repository description identifies it as a story mod for Jak 3 (OpenGOAL).
- Latest inspected release is `v3`, published 2026-11-24, with a Windows archive named `windows-v3.zip` (about 1.61 GB).
- The v3 release notes describe a separate-save new adventure, `Jak 4: The Eco Legacy`, launched from the title menu, with a Precursor sanctuary story setting and mission fixes.
- Earlier release notes describe broad modifications including Jak 4 HUD/START menu changes, new ending/cutscene flow, custom mission changes, a spawn menu and level-loading options.
- The public source repository's recursive default-branch tree currently contains only `README.md` and a large promotional image. The README itself is only a one-line project description.
- The latest v3 release contains a single Windows ZIP asset. It does not expose a source tree, catalog JSON, build workflow or source-level documentation in this public repository snapshot.

### Implications for Forgotten Frontier

This is a strong proof that a substantial Jak 3 story mod can be distributed as a large OpenGOAL mod archive, and that title-menu entry points and separate save data are part of the design space for Jak 4-style experiences.

However, the public repository alone does not reveal the implementation of the story mod. The release ZIP is roughly 1.61 GB and its contents have not been inspected here; do not infer its internal directory structure or copy proprietary/third-party assets. The release archive should not be downloaded or treated as an open source base without first checking redistribution rights and package contents.

Use this project as a player-experience and feature-scope reference, and use the Jak 3 Multiplayer project's documented release workflow as the technical build/package reference. Forgotten Frontier remains original code and assets, with its own separate level and saves.

### Design cues worth carrying forward

- Make the first Forgotten Frontier experience accessible as a distinct adventure entry point once the level is technically stable.
- Preserve original Jak 3 progression and saves; use a separate save profile for the custom story when the mod architecture supports it.
- Build the story in playable slices: level loading, spawn/camera/collision, then mission flow, objectives, NPCs and cutscenes.
- Do not imitate The Eco Legacy's story, characters, assets, UI art or proprietary implementation; only use it as evidence of what a Jak 3 story mod can achieve.

### Evidence limits

The public source tree is not sufficient to reverse-engineer the implementation. For a true source-level comparison, the creator would need to publish or provide the source/project tree or explicit permission and a distributable development package. A compiled release ZIP is not equivalent to source code.

## Pinned bootstrap path (2026-12-08)

The actual base repository is `whozghiar/jak-project`, branch `master-dev`, pinned for this bootstrap at commit `693a6e9a6808d9585e71016584f691b73401f0b3`. Its current tree contains the Jak 3 GOAL sources, custom-level test-zone example, CMake build system, task definitions and release workflow. The related `whozghiar/jak3-multiplayer` repository is a mod derived from that base, not the clean base itself.

Added `tools/bootstrap_frontier_mod_base.py` to clone that exact revision into a new destination and invoke the existing guarded staging helper. It refuses to overwrite an existing destination, verifies the resulting commit SHA, and does not initialize the optional modding-knowledge submodule. This keeps the large upstream source tree outside this focused project repository.

The upstream release workflow is owner-only and belongs to the upstream repository. It must not be assumed runnable from this project. A release must be built and published from an ImpactSpine-owned mod repository/workflow after local compilation and cold-boot validation. The bootstrap script is only the first source-integration step; it does not create a distributable Launcher package.
