# OpenGOAL Launcher distribution plan

## How the Launcher discovers mods

The OpenGOAL Launcher does not automatically scan arbitrary GitHub repositories. It consumes a publicly accessible Mod Source JSON URL. A mod listing then points to a versioned GitHub Release bundle for each supported platform.

Official references:
- FAQ: https://opengoal.dev/docs/faq/
- Mod Source example/schema: https://github.com/open-goal/launcher/blob/HEAD/fixtures/mock-mods.json
- ModBase release workflow: https://github.com/OpenGOAL-Mods/OG-Mod-Base/blob/main/.github/workflows/cut-release.yaml
- ModBase release pipeline: https://github.com/OpenGOAL-Mods/OG-Mod-Base/blob/main/.github/workflows/mod-release-pipeline.yml

## Current repository state

The project repository is public, and active development is isolated on `feature/forgotten-frontier`. The `main` branch remains untouched. Public visibility alone does not make this repository a Launcher mod source: a valid Mod Source JSON and compatible release bundles are still required.

## Remaining steps before listing

1. Confirm the current Mod Source schema and supported Jak 3 mod packaging requirements against the Launcher and OG-Mod-Base implementations.
2. Port/adapt the project to the appropriate OG-Mod-Base structure and workflow. Do not assume its default game setup works unchanged for Jak 3.
3. Build the full mod bundle with the expected OpenGOAL toolchain and game-specific files. The current branch contains a custom-level source scaffold and GLB blockout, not a complete standalone toolchain bundle.
4. Compile and test the level against the user's Jak 3 install.
5. Publish a GitHub Release with a valid platform bundle.
6. Host a public Mod Source JSON document that follows the Launcher schema and references the release assets.
7. Add the Mod Source URL in Launcher Settings > Mods and verify that the listing installs and launches correctly.

## Security and licensing

The Launcher warns that third-party mods can execute unverified code. Only publish code and assets that the project owner intends to distribute. Never commit retail ISOs, extracted game archives, copyrighted audio banks, or proprietary executable assets.
