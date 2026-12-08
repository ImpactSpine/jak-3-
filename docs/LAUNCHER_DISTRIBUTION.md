# OpenGOAL Launcher distribution plan

## Launcher discovery and source metadata

The OpenGOAL Launcher uses a publicly accessible Mod Source JSON URL; it does not automatically list arbitrary GitHub repositories. The official FAQ links the Mod Source schema:
- Official FAQ: https://opengoal.dev/docs/faq/
- Launcher example JSON: https://github.com/open-goal/launcher/blob/HEAD/fixtures/mock-mods.json

The fixture currently uses a top-level `schemaVersion`, `sourceName`, `lastUpdated`, and `mods` object. Each mod entry includes fields such as `displayName`, `description`, `authors`, `tags`, `supportedGames`, `versions`, and platform-specific release asset URLs. The version entries include `version`, `publishedDate`, `supportedGames`, `settings`, and `assets`. The final source must be validated against the current Launcher schema rather than treating this example as an exhaustive specification.

## Release bundle format

The JakMods FAQ states that the Launcher downloads a GitHub Release bundle of the `jak-project` and recommends forking OG-Mod-Base because it provides a release-bundling workflow:
- JakMods FAQ: https://jakmods.dev/docs/faq/
- OG-Mod-Base: https://github.com/OpenGOAL-Mods/OG-Mod-Base
- Cut release workflow: https://github.com/OpenGOAL-Mods/OG-Mod-Base/blob/main/.github/workflows/cut-release.yaml
- Release pipeline: https://github.com/OpenGOAL-Mods/OG-Mod-Base/blob/main/.github/workflows/mod-release-pipeline.yml

The current OG-Mod-Base release workflow explicitly has a `jak3` support input, so the release pipeline can mark a bundle as supporting Jak 3. However, the current base README still describes a Jak 1-oriented asset layout (including `game/assets/jak1/`). A Jak 3 project must therefore be checked and adapted to the actual Jak 3 source/data layout before relying on the template unchanged.

## Current repository state

The project repository is public, and active development is isolated on `feature/forgotten-frontier`. The `main` branch remains untouched. Public visibility alone does not make this repository a Launcher mod source: a valid Mod Source JSON and compatible release bundles are still required.

## Remaining steps before listing

1. Confirm the current Mod Source schema and the exact release bundle layout produced by OG-Mod-Base.
2. Adapt the base workflow and data layout for Jak 3; explicitly set Jak 3 as a supported game in release metadata.
3. Build the full mod bundle with the expected OpenGOAL toolchain and game-specific files. The current branch contains a custom-level source scaffold and GLB blockout, not a complete standalone toolchain bundle.
4. Compile and test the level against the user's Jak 3 install.
5. Publish a GitHub Release with a valid platform bundle.
6. Host a public Mod Source JSON document that follows the Launcher schema and references the release assets.
7. Add the Mod Source URL in Launcher Settings > Mods and verify that the listing installs and launches correctly.

## Security and licensing

The Launcher warns that third-party mods can execute unverified code. Only publish code and assets that the project owner intends to distribute. Never commit retail ISOs, extracted game archives, copyrighted audio banks, or proprietary executable assets.


## Why clicking the current entry opens Chrome (Launcher source audit, 2026-12-08)

The official Launcher's current source distinguishes two different card types:

- A normal installable mod card navigates internally to `/:game_name/mods/:source_name/:mod_name`. It is populated from a compatible version entry with a platform archive URL.
- An external mod card is rendered as an HTML link with `target="_blank"` and `href=externalLink`; clicking it intentionally opens the system browser. The Launcher classifies a mod as external whenever `externalLink` is non-null.
- A mod without an external link and without a compatible release is not listed as an available installable mod. It cannot provide a working Install/Play page.

Therefore, merely changing the GitHub URL or adding a title/description is insufficient. The correct fix is to publish a real Jak 3-compatible archive, put its HTTPS release URL in a `versions` entry, and omit `externalLink`. The Launcher then uses its native mod page and its built-in Install/Play, Versions and Advanced controls.

A draft catalog now lives at `mod-source/index.json`. It has no `externalLink` and intentionally has an empty `versions` array. It is not yet a live source and must not be added to Launcher: without a real package it would not be installable. `tools/validate_launcher_catalog.py` validates the draft and provides a stricter `--release` gate that fails until a real Windows archive URL is supplied. This prevents accidentally publishing another browser-only card or a fake download.
