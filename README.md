# Jak 3 – Forgotten Frontier

Experimental OpenGOAL-based Jak 3 custom-level project.

> **Status: early prototype / not build-verified.** The repository is public and contains a first technical terrain blockout, but the level has not yet been compiled or loaded in Jak 3. It is not an installable OpenGOAL mod.

## Goals
- Develop a new custom Jak 3 level named **Forgotten Frontier**.
- Keep the original Jak 3 source and level definitions intact.
- Build original level geometry, GOAL code and dependencies against the OpenGOAL custom-level pipeline.
- Verify the level in-game before publishing a launcher-ready mod package.

## Repository layout
- `custom_assets/jak3/levels/frontier/` – level JSONC, DGO descriptor and original GLB blockout.
- `goal_src/jak3/levels/frontier/` – level-specific GOAL source.
- `docs/` – development notes and validation checklist.
- `tools/` – GLB structural validator, reproducible terrain blockout generator and safe Jak 3 source-integration helper (`prepare_frontier.py`).
- `patches/` – proposed source integration snippets; not yet approved for direct application.

## First local build\n\nSee [`docs/FIRST_BOOT_JAK3.md`](docs/FIRST_BOOT_JAK3.md). The optional staging helper copies the level assets and applies the two guarded source registrations to a matching Jak 3 `jak-project` checkout:\n\n```bash\npython tools/prepare_frontier.py /path/to/jak-project\n```\n\nThe helper creates backups before editing and refuses to overwrite different existing level assets or a used `0x129` level index. It does not run the compiler or game.\n\n## Requirements
- OpenGOAL Launcher and a legally obtained Jak 3 game installation.
- A matching OpenGOAL `jak-project` source checkout.
- Blender or another glTF 2.0 editor for level geometry.
- The OpenGOAL tools required by the custom-level build pipeline.

## Compatibility and asset policy
The official Jak 3 `test-zone` is used as a reference, not as a level to overwrite. The new level needs unique identifiers for its level symbol, level index, actor ID range, region ID range and DGO name. Proposed identifiers remain unverified until checked against the exact source checkout.

The current GLB is a small, original vertex-colored ground-grid blockout used to establish the asset pipeline. It is not the final environment.

Do not commit retail game archives, extracted proprietary assets, audio banks or executable files. Use original project assets or assets with compatible redistribution rights.

## Milestones
1. Inspect the official Jak 3 `test-zone` example. **Complete.**
2. Establish an independent level descriptor and original GLB blockout. **In progress; builder validation pending.**
3. Compile with the OpenGOAL tools.
4. Load in Jak 3 and verify spawn, collision, camera and level transition.
5. Package as an OpenGOAL mod and add a Mod Source entry only after a successful test.

## License
Project-specific source and original assets will be licensed separately after their provenance and contributor terms are finalized. OpenGOAL and game assets retain their respective licenses and ownership.
