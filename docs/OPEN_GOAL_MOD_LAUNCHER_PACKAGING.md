# OpenGOAL Launcher mod packaging plan

## Objective

Distribute **Jak 4: Legacy of the Dark Makers – Forgotten Frontier** through OpenGOAL Launcher's native Mods interface, with the mod installed and run as a separate OpenGOAL instance. The vanilla Jak 3 installation must remain untouched.

This document describes the target packaging contract. It does **not** claim that a Launcher-compatible archive currently exists.

## Launcher discovery and catalog

The official Launcher FAQ specifies this user flow:

1. Add a public Mod Source URL in **Settings → Mods**.
2. Open the installed game's page and choose **Features → Mods**.
3. Select an available mod to install its latest release.
4. Manage/play the installed mod from its own page.

The source is a public JSON document. The current Launcher fixture/schema uses this shape:

- Root: `schemaVersion`, `sourceName`, `lastUpdated`, `mods`.
- Each `mods` entry: `displayName`, `description`, `authors`, `tags`, `supportedGames`, artwork URLs, `versions`, `perGameConfig`, and `externalLink`.
- Each installable version: `version`, `publishedDate`, `supportedGames`, `settings`, and `assets`.
- `assets` provides platform archive URLs (Windows, Linux and macOS where supported).
- A listing with `versions: []` and an `externalLink` is an external listing, not an installable package.

The project must not publish an installable version entry until its release archives exist and are verified.

## Mod archive architecture

OpenGOAL community mod-base repositories describe a mod as a separate OpenGOAL project distribution, not merely a loose level file. The base layout includes the platform OpenGOAL executables/toolchain, project data, GOAL source and custom assets. The Launcher downloads/extracts that archive and configures the mod against the user's legally obtained game data.

The release packaging must be based on a current Jak 3-compatible mod-base revision and validated against the current Launcher version. Do not copy the Jak 1 layout or assume old community templates are current.

Expected package work:

1. Select and pin a current mod-base/toolchain revision compatible with Jak 3.
2. Integrate only original Forgotten Frontier source and assets into that base.
3. Keep the mod's GOAL level registration, level-info registration and generated-level build target inside the mod tree.
4. Build the level object and `FRONTIER.DGO` using the pinned Jak 3 toolchain.
5. Exclude retail ISO files, extracted retail assets, proprietary audio/data archives, user saves and other copyrighted game material.
6. Produce a release archive in the exact directory layout expected by the Launcher/mod-base.
7. Test a clean install from the Mod Source in OpenGOAL Launcher using the user's own vanilla Jak 3 installation/ISO.
8. Verify that installing, launching and uninstalling the mod does not overwrite the vanilla Jak 3 project or installation.
9. Publish the release archive and only then add its platform URL to the catalog version.

## Current repository gap

The current `ImpactSpine/jak-3-` branch is a focused custom-level development repository. It contains the Forgotten Frontier descriptor, original GLB blockout, GOAL registration snippets, a guarded staging helper and documentation. It does **not** currently contain:

- a complete Launcher mod-base tree;
- the platform OpenGOAL executable bundle required by a distributable mod archive;
- a generated and tested `frontier.go`;
- a generated and tested `FRONTIER.DGO`;
- release archives;
- a published installable Mod Source catalog entry.

The current development helper stages into an existing `jak-project` source checkout. That workflow is not the final Launcher installation workflow and must not be presented as one.

## Acceptance gates

A Launcher release is blocked until all of these are true:

- [ ] The chosen mod base is confirmed to support Jak 3 and the current Launcher package format.
- [ ] The original Forgotten Frontier source is integrated without overwriting vanilla Jak 3 files.
- [ ] The custom level builder generates `frontier.go`.
- [ ] The DGO tool generates `FRONTIER.DGO`.
- [ ] The mod starts from the Launcher's mod page.
- [ ] `frontier-start` appears and loads correctly.
- [ ] Spawn, visible geometry, collision, camera and basic traversal are tested in-game.
- [ ] The archive contains no retail game data or user-specific files.
- [ ] A clean Launcher install and uninstall are verified.
- [ ] The Mod Source JSON validates against the current Launcher schema and references real release assets.

## Safety and scope

Keep development on `feature/forgotten-frontier`. Do not change `main`, overwrite the vanilla Jak 3 installation, publish a fake/empty release, or bundle copyrighted retail assets. The immediate gameplay target remains the first playable Forgotten Frontier slice; broader Jak 4 regions and story systems come later.

## References

- OpenGOAL FAQ – native Launcher mods and Mod Source instructions: https://opengoal.dev/docs/faq/
- OpenGOAL Launcher Mod Source schema fixture: https://github.com/open-goal/launcher/blob/HEAD/fixtures/mock-mods.json
- OpenGOAL community mod-base template: https://github.com/OpenGOAL-Mods/OG-Mod-Base
- OpenGOAL mod-base example repository: https://github.com/OpenGOAL-Unofficial-Mods/ng-


## Jak 3 mod-base compatibility audit (2026-12-08)

An initial audit examined two Jak 1-oriented templates and concluded they were not suitable as a direct Jak 3 base. That conclusion was incomplete: a subsequent search found a working Jak 3-specific mod repository, `whozghiar/jak3-multiplayer`, whose README explicitly says it was created from a Jak 3 modding fork of `jak-project`. Its root `index.json`, release assets and owner-restricted release workflow provide a much closer reference for our target. See `docs/JAK3_MOD_BASE_MIGRATION.md` for the corrected migration plan.

### Evidence inspected

- `OpenGOAL-Mods/OG-Mod-Base` README and `AGENTS.md` (Jak 1-oriented example).
- `OpenGOAL-Unofficial-Mods/ng-` README and root/data directory listings (Jak 1-oriented example).
- `whozghiar/jak3-multiplayer` README, root `index.json`, Jak 3 source tree, and `.github/workflows/release.yml`.
- `open-goal/launcher` `fixtures/mock-mods.json`.
- Official OpenGOAL FAQ mod-source and installation flow: https://opengoal.dev/docs/faq/

This is repository/schema inspection only. No Forgotten Frontier package archive or in-game build has been produced.
