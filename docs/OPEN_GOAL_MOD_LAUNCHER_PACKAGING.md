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

Two public community repositories were inspected before choosing a packaging base:

- `OpenGOAL-Mods/OG-Mod-Base` README describes the template's maintained content paths as `/goal_src`, `/custom_assets/jak1/`, and binaries under `/out/build/Release/`. Its current README's custom-navmesh example is Jak 1-focused. Its root does not expose a populated `data/` project tree.
- `OpenGOAL-Unofficial-Mods/ng-` README also describes the base as Jak 1-focused. Its tracked layout contains `data/game/assets/jak1/`, `data/goal_src`, and the Windows binaries `goalc.exe`, `gk.exe`, and `extractor.exe`.

Neither repository is currently verified as a Jak 3-ready mod base. It would be unsafe to transplant the existing Jak 3 custom-level project into either template and claim Launcher compatibility.

### Decision

Do not fork either Jak 1 template as if it were a Jak 3 base. First identify a current, redistributable Jak 3 mod-base or construct a Jak 3-specific packaging branch from a matching OpenGOAL Jak 3 source/toolchain revision, then verify the Launcher archive contract.

The Launcher catalog schema supports a normal mod entry with artwork, version metadata, platform archive URLs, and `externalLink: null`. A catalog entry with `versions: []` plus a non-null `externalLink` is explicitly an external listing and opens the external website. The official FAQ states that selecting an available mod installs its latest version; after installation, selecting it opens the dedicated mod page.

For that reason, the current catalog entry intentionally remains an external development listing until a real release archive is built. Removing `externalLink` while leaving no version would not produce a truthful installable release and is not being used as a cosmetic workaround.

### Evidence inspected

- `OpenGOAL-Mods/OG-Mod-Base` README and `AGENTS.md`.
- `OpenGOAL-Unofficial-Mods/ng-` README and root/data directory listings.
- `open-goal/launcher` `fixtures/mock-mods.json`.
- Official OpenGOAL FAQ mod-source and installation flow: https://opengoal.dev/docs/faq/

This audit is a repository/schema inspection only. No package archive or in-game build has been produced.
