# Jak 3 – Forgotten Frontier

Experimental OpenGOAL-based Jak 3 custom-level project.

> **Status: locally build-verified prototype; not yet runtime-verified or installable.** The project owner successfully built the Jak 3 mod-base checkout with OpenGOAL and generated `frontier.go`, `frontier.fr3`, and `FRONTIER.DGO` on their Windows machine. The level has not yet been cold-booted or loaded in Jak 3, so spawn, camera, collision, traversal, and respawn remain unverified. No Launcher-ready archive exists.

## Goals
- Develop a new custom Jak 3 level named **Forgotten Frontier**.
- Keep the original Jak 3 installation and source tree untouched during normal use.
- Build original level geometry, GOAL code and dependencies against the OpenGOAL custom-level pipeline.
- Verify the level in-game before publishing a Launcher-ready mod package.

## Repository layout
- `custom_assets/jak3/levels/frontier/` – level JSONC, DGO descriptor and original GLB blockout.
- `goal_src/jak3/levels/frontier/` – level-specific GOAL source.
- `docs/` – development notes, builder audit and Launcher packaging plan.
- `tools/` – GLB structural validator, reproducible terrain blockout generator and guarded source-integration helper.
- `patches/` – proposed source integration snippets.

## Current development workflow

The first geometry-only prototype has passed a reported local OpenGOAL `(mi)` build in the owner's pinned Jak 3 mod-base checkout. The staging helper itself remains non-building: it validates and stages assets/source registrations only. Reproduce the build using the local procedure in [First boot and local build](docs/FIRST_BOOT_JAK3.md); runtime loading still requires the owner's Jak 3 installation.

See:
- [First boot and local build](docs/FIRST_BOOT_JAK3.md)
- [OpenGOAL builder audit](docs/OPEN_GOAL_BUILDER_AUDIT.md)
- [Launcher packaging plan](docs/OPEN_GOAL_MOD_LAUNCHER_PACKAGING.md)
- [Launcher catalog draft](mod-source/README.md)

The helper supports a read-only preflight:

```bash
python tools/prepare_frontier.py /path/to/jak-project --check
```

The user does not need to run this now. The helper is a development aid, not the eventual mod installer.

## OpenGOAL Launcher distribution

The intended delivery is a separate Jak 3 mod installed from the Launcher's **Settings → Mods** source list, then selected under **Jak 3 → Features → Mods**. The official Launcher expects a public JSON mod-source catalog and downloadable platform release archives. The draft catalog is in `mod-source/index.json`; it deliberately has no `externalLink` and no release yet, so it is not installable and must not be added to Launcher until the archive exists. An `externalLink` entry opens a browser tab rather than the native mod page.

The final mod archive must be built and tested against the OpenGOAL mod-base layout and must not contain retail ISO files, extracted proprietary game data, or other copyrighted game assets. The Launcher uses the user's own vanilla installation/ISO as the source for game data.

**Do not add this project as an installable catalog entry until a real release archive exists and has passed a local Launcher install test.** The exact package contents and build steps are tracked in [the packaging plan](docs/OPEN_GOAL_MOD_LAUNCHER_PACKAGING.md).

## Requirements
- OpenGOAL Launcher and a legally obtained Jak 3 game installation.
- A matching OpenGOAL Jak 3 source/toolchain checkout for development.
- Blender or another glTF 2.0 editor for level geometry.

## Compatibility and asset policy
The official Jak 3 `test-zone` is used as a reference, not as a level to overwrite. The new level needs unique identifiers for its level symbol, level index, actor ID range, region ID range and DGO name. Proposed identifiers remain unverified until checked against the exact source/toolchain revision.

The current GLB is a small, original vertex-colored ground-grid blockout used to establish the asset pipeline. It is not the final environment.

Do not commit retail game archives, extracted proprietary assets, audio banks or executable files. Use original project assets or assets with compatible redistribution rights.

## Milestones
1. Inspect the official Jak 3 `test-zone` example. **Complete.**
2. Establish an independent level descriptor and original GLB blockout. **Complete.**
3. Validate and compile the level with the matching OpenGOAL toolchain. **Locally completed; generated GOAL object, FR3 and DGO verified by the owner.**
4. Load in Jak 3 and verify spawn, collision, camera and level transition. **Pending runtime verification.**
5. Adapt the tested project to the OpenGOAL mod-base distribution layout.
6. Build platform release archives, publish the Mod Source catalog and test installation from the Launcher without altering vanilla Jak 3.

## License
Project-specific source and original assets will be licensed separately after their provenance and contributor terms are finalized. OpenGOAL and game assets retain their respective licenses and ownership.
