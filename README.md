# Jak 3 – Forgotten Frontier

Experimental OpenGOAL-based Jak 3 custom-level project.

> **Status: prototype / not yet build-verified.** This branch currently contains project documentation and a validation plan. It is not an installable OpenGOAL mod yet.

## Goals
- Develop a new custom Jak 3 level named **Forgotten Frontier**.
- Keep the original Jak 3 source and level definitions intact.
- Build custom level assets and GOAL code against the OpenGOAL custom-level pipeline.
- Verify the level in-game before publishing a launcher-ready mod package.

## Repository layout
- `docs/` – development notes and build checklist.
- `mod/` – project-specific mod files and assets (to be added).
- `patches/` – proposed source integration snippets (to be added after source validation).
- `.github/workflows/` – future validation and packaging automation.

## Requirements
- OpenGOAL Launcher and a legally obtained Jak 3 game installation.
- A matching OpenGOAL `jak-project` source checkout.
- Blender or another glTF 2.0 editor for level geometry.
- The OpenGOAL tools required by the custom-level build pipeline.

## Compatibility and asset policy
The official Jak 3 `test-zone` is used as a reference, not as a level to overwrite. The new level needs unique identifiers for its level symbol, level index, actor ID range, region ID range and DGO name.

Do not commit retail game archives, extracted proprietary assets, audio banks or executable files. Use original project assets or assets with compatible redistribution rights.

## Milestones
1. Inspect the official Jak 3 `test-zone` example.
2. Build an independent minimal Forgotten Frontier level.
3. Compile with the OpenGOAL tools.
4. Load in Jak 3 and verify spawn, collision, camera and level transition.
5. Package as an OpenGOAL mod and add a Mod Source entry only after a successful test.

## License
Project-specific source and original assets will be licensed separately after their provenance and contributor terms are finalized. OpenGOAL and game assets retain their respective licenses and ownership.
