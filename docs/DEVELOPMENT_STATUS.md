# Forgotten Frontier – Development status

## Confirmed reference facts
- The user's Jak 3 `level-info.gc` already contains a `test-zone` entry (level index `0x128`).
- The local source file `test-zone-obs.gc` defines test-zone object/animation code.
- The official OpenGOAL Jak 3 custom-level example uses a JSONC level description, a GLB background mesh, a DGO descriptor and GOAL object code.
- The upstream example also references custom actors, textures and art groups; these must not be copied blindly into a new level.

## Proposed independent identifiers
These are proposals, not compiler-verified:
- GOAL level symbol: `frontier`
- Display/long name: `frontier`
- Nickname: `frt`
- DGO filename: `FRT.DGO`

Inspect current game sources and builder constraints before adopting them.

## Validation checklist
- [ ] Inspect full upstream Jak 3 test-zone JSONC schema.
- [ ] Create minimal independent JSONC without test-zone-only actors, textures or art groups.
- [ ] Create matching GLB and verify glTF 2.0 export settings.
- [ ] Create DGO descriptor and verify every referenced object/art-group exists.
- [ ] Add unique level-load information without modifying test-zone.
- [ ] Add build directives in the correct Jak 3 game.gp section.
- [ ] Run OpenGOAL level builder and compiler.
- [ ] Load in-game and verify spawn, camera, collision and transitions.
- [ ] Only after success, create a launcher-compatible package and publish a release.

## Current limitations
This branch currently documents the project and planned integration. It does not claim the level is compiled, launchable, or installable. Do not copy integration snippets into a live game source checkout until all generated paths and symbol identifiers have been verified.
