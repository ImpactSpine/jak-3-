# Forgotten Frontier – Development status

## Verified in this branch
- The repository is public and development continues on `feature/forgotten-frontier`; `main` is kept separate from experimental integration.
- The level folder contains a JSON descriptor, a DGO descriptor containing the generated level object, and an original GLB blockout mesh.
- A dependency-free validator checks the descriptor and GLB container in `tools/validate_level_assets.py`; GitHub Actions runs it on pushes and pull requests. The validator now checks GLB chunk alignment, exact BIN-buffer length, bufferView bounds, accessor element bounds/strides, and unsigned triangle-index accessor types.
- The GLB is an original glTF 2.0 binary blockout with a 9×9 terrain grid plus six low-profile platform boxes: 225 vertices and 200 triangles in one indexed primitive. It has vertex colors, generated normals, a raised eastern shelf, a low saddle/pass, and gently varying basin/ridge elevations. The validator additionally checks triangle area, duplicate faces, unit normals, and winding/normal consistency.
- The mesh remains technical collision-first blockout geometry, not final Forgotten Frontier environment art. It has not yet been loaded through the OpenGOAL level builder.
- The descriptor uses an empty `region_trees` object because the prototype defines no regions. The inspected Jak 3 builder skips region-tree generation when this object is empty.
- `docs/LEVEL_GEOMETRY_RULES.md` records confirmed glTF/collision behavior from the inspected upstream extractor, including the default collision treatment of mesh primitives and the need to keep decorative geometry out of collision.
- The official OpenGOAL Jak 3 test-zone JSONC and DGO descriptor have been inspected as references. Their test actors, textures and art-group dependencies are not copied into this level.
- The user's supplied Jak 3 source archive was inspected for the existing custom-level integration pattern and level-load index. In that inspected source revision, `test-zone` uses `0x128` and `0x129` is unused.

## Proposed identifiers (recheck against the exact local source revision)
- GOAL level symbol / long name: `frontier`
- ISO name: `FRONTIER`
- Nickname: `ffr`
- DGO filename: `FRONTIER.DGO`
- Actor base ID: `200`
- Region base ID: `100`
- Proposed level-load index: `0x129`

The level-load index was checked against the user's supplied source archive, but should be rechecked if their local checkout differs. Actor and region base IDs remain provisional and must be checked before adding actors or regions.

- `docs/FIRST_BOOT_JAK3.md` documents the exact source integration, `(mi)` build, debug-mode launch and Continue-menu test sequence. The `bg-custom` helper is commented out in the inspected Jak 3 debug source, so the Jak 1 direct-load instruction must not be blindly applied.
- `docs/GAMEPLAY_BLOCKOUT_PLAN.md` defines the first traversal graph. `docs/TRAVERSAL_BLOCKOUT_V1.md` documents the six generated platforms, regeneration commands and runtime acceptance criteria. These remain unverified in-game.
- The GLB validator was hardened in commits `9126bc7ec7ee78bafee5eb7e8fbfe6c4f4be7c13` and `08017abc605497c5e971a6c4137c7d0f8daa523f`. The complete validator changes pass GitHub Actions run `48102493363` (conclusion: success). This remains structural validation, not an OpenGOAL build or game test.

## Remaining validation checklist
- [x] Inspect the upstream Jak 3 builder and glTF extractor: empty actor arrays and actor-group arrays are handled; empty region-tree objects skip region generation; mesh primitives are extracted into collision by default unless explicitly ignored.
- [x] Confirm the first validator-hardening commit passes GitHub Actions (`48102197806`, conclusion: success).
- [x] Confirm the latest binary-index and vertex-attribute checks pass GitHub Actions (`48102493363`, conclusion: success).
- [x] Run the new triangle-degeneracy, duplicate-face and winding/normal checks in GitHub Actions (`48103464019`, conclusion: success).
- [ ] Run the actual OpenGOAL level builder against this descriptor and regenerated traversal mesh.
- [x] Confirm no actor or region entries are currently defined in the new level; the proposed base ranges are dormant until actors/regions are added. Check for collisions before adding either.
- [x] Confirm `0x129` is unused in the inspected `level-info.gc`; recheck if the local source revision differs.
- [ ] Adapt the proposed entry to the exact local `level-info.gc` structure and compile it.
- [x] Verify the custom-level integration pattern against the user's supplied `game.gp` and the upstream Jak 3 example.
- [ ] Apply the integration directives in the user's source checkout and run the builder/compiler.
- [ ] Load the level in Jak 3 and verify spawn, camera, collision, visibility and transitions.
- [x] Add a first-pass six-platform traversal layout to the reproducible GLB generator.
- [ ] Regenerate and commit the traversal GLB, then replace the blockout with original Forgotten Frontier environment art, landmarks and gameplay spaces.
- [ ] Only after a successful in-game test, prepare and verify the ModLauncher release and Mod Source metadata.

## Important limitation

This project is not yet compiled, playable, or installable. A passing GitHub Actions asset check validates only the descriptor/GLB structure; it does not prove that the OpenGOAL level builder accepts the level or that Jak 3 can load the DGO. The repository connector can edit and inspect GitHub files, but it does not provide the user's local OpenGOAL compiler, game executable, or runtime.
