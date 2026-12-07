# OpenGOAL Launcher distribution plan

## How the Launcher discovers mods

The OpenGOAL Launcher does not automatically scan arbitrary GitHub repositories. It consumes a publicly accessible Mod Source JSON URL. A mod listing then points to a versioned GitHub Release bundle for each supported platform.

Official FAQ: https://opengoal.dev/docs/faq/
Mod Source example/schema: https://github.com/open-goal/launcher/blob/HEAD/fixtures/mock-mods.json
ModBase release workflow: https://github.com/OpenGOAL-Mods/OG-Mod-Base/blob/main/.github/workflows/cut-release.yaml
ModBase release pipeline: https://github.com/OpenGOAL-Mods/OG-Mod-Base/blob/main/.github/workflows/mod-release-pipeline.yml

## Current repository state

This repository is currently private. A private Mod Source URL and private GitHub release assets cannot be consumed by other Launcher users. Do not switch repository visibility without an explicit decision from the owner.

## Remaining steps before listing

1. Port the Jak 3 project to the current OG-Mod-Base structure/workflow. The upstream template currently has a Jak 1-centric default setup; do not assume it works unchanged for Jak 3.
2. Build the full mod bundle with the expected OpenGOAL toolchain and game-specific files. The current branch contains only the custom-level source scaffold and GLB, not a complete standalone toolchain bundle.
3. Compile and test the level against the user's Jak 3 install.
4. Publish a GitHub Release with a valid platform bundle.
5. Host a public Mod Source JSON document that follows the Launcher schema and references the release assets.
6. Make the source and release publicly readable, then add the Mod Source URL in Launcher Settings > Mods.

## Security and licensing

The Launcher warns that third-party mods can execute unverified code. Only publish code and assets that the project owner intends to distribute. Never commit retail ISOs, extracted game archives, copyrighted audio banks, or proprietary executable assets.
