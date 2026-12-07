# Forgotten Frontier – Development status

## Verified in this branch
- The repository is public and development continues on `feature/forgotten-frontier`; `main` is not used for experimental integration.
- The level folder contains a JSONC description, a DGO descriptor containing the generated level object, and an original GLB blockout mesh.
- A dependency-free validator now checks the JSON descriptor and GLB container in `tools/validate_level_assets.py`; GitHub Actions runs it on pushes and pull requests.
- The GLB was replaced with a structurally valid glTF 2.0 binary container: its declared file length matches its actual length, its JSON and BIN chunks are present, and it contains a 5×5 vertex-color ground grid with normals and triangle indices.
- The mesh is only a technical blockout floor. It is not the Forgotten Frontier environment art and has not yet been loaded through the OpenGOAL level builder.
- The official OpenGOAL Jak 3 test-zone JSONC and DGO descriptor have been inspected as references. Their test actors, textures and art-group dependencies are not copied into this level.

## Identifiers currently proposed (not collision-checked)
- GOAL level symbol / long name: `frontier`
- ISO name: `FRONTIER`
- Nickname: `ffr`
- DGO filename: `FRONTIER.DGO`
- Actor base ID: `200`
- Region base ID: `100`
- Level-load index: `0x129` (not present in the inspected upstream `goal_src/jak3/engine/level/level-info.gc`; the existing custom `test-zone` entry is `0x128`).

These values are scaffolding only. They must be checked against the exact Jak 3 source checkout and the level builder before integration.

## Remaining validation checklist
- [x] Inspect the upstream Jak 3 builder: empty actor arrays and actor-group arrays are handled; region trees are processed only when non-empty, and empty `regions` arrays are accepted by the region parser.
- [ ] Run the actual OpenGOAL level builder against this descriptor and mesh.
- [x] Confirm no actor or region entries are currently defined in the new level; the proposed base ranges are dormant until actors/regions are added. Check for collisions before adding either.
- [x] Confirm `0x129` is unused in the inspected upstream Jak 3 `level-info.gc` (the user's supplied source was previously reported to contain `test-zone` at `0x128`). Recheck if the local source revision differs.
- [ ] Adapt the proposed entry to the exact local `level-info.gc` structure and compile it.
- [x] Verify the custom-level integration pattern against upstream `goal_src/jak3/game.gp`: `(build-custom-level ...)`, `(goal-src ... "process-focusable")`, then `(custom-level-cgo ...)` in the Example Custom Level section.
- [ ] Apply the two directives in the user's source checkout and run the builder/compiler.
- [ ] Run the OpenGOAL custom-level builder and GOAL compiler.
- [ ] Load the level in Jak 3 and verify spawn, camera, collision, visibility and transitions.
- [ ] Replace the flat blockout with the actual Forgotten Frontier environment, landmarks, routes and gameplay spaces.
- [ ] Only after a successful in-game test, prepare the ModLauncher release and Mod Source metadata.

## Important limitation
This project is not yet compiled, playable, or installable. A valid GLB container is only one prerequisite; it does not prove that the level builder accepts the JSONC or that the game can load the DGO. Do not copy the proposed integration snippets into a live source checkout until the identifiers and build directives have been checked.
