# Forgotten Frontier – Development status

## Verified in this branch
- The upstream OpenGOAL Jak 3 builder and glTF extractor were re-inspected at `open-goal/jak-project` commit `acf0c39262c03b9df5f4e2b7ff377c593cd2ae88` (2026-11-28 snapshot). The exact user's local Launcher/toolchain revision is still unknown and must be checked before build.
- The inspected builder uses `parse_commented_json`, reads `actors` as a required field, and skips actor-group/region generation when those arrays/objects are empty.
- The inspected collision extractor processes every mesh primitive unless node/material extras explicitly set `set_collision` and `ignore`; the current GLB has no such extras, so the complete terrain/platform primitive participates in collision.
- `set_invisible` is checked by the TFRAG render extractor but not by the collision extractor. Future decorative meshes must explicitly opt out of collision; hiding them is not sufficient.
- Non-empty `textures` or `art_groups` trigger ISO lookup/decompilation in the inspected builder. The current empty dependency lists avoid that path for the first geometry-only build.
- Development is isolated on feature/forgotten-frontier; main is not modified.
- The level folder contains the JSON descriptor, DGO descriptor and original GLB blockout.
- The GLB is an original glTF 2.0 binary blockout: 9×9 terrain grid plus six low-profile platform boxes, 225 vertices and 200 triangles in one indexed primitive. Platform tops use 17×17 footprint sampling plus a 0.05-unit underside clearance; regression tests independently sample footprints at 41×41 resolution.
- The asset validator checks GLB chunk alignment, declared buffer length, bufferView/accessor bounds, index stream bounds, finite vertex attributes, normalized normals, triangle area, duplicate faces and winding/normal consistency. It also enforces the geometry-only descriptor contract so CI and local staging reject the same premature dependencies.
- The mesh is still collision-first technical blockout geometry. It has not been loaded through the OpenGOAL level builder.
- Empty region_trees, actors and actor_groups are intentional for this first prototype. The inspected Jak 3 builder accepts these empty structures.
- Upstream Jak 3 test-zone source confirms the custom-level registration pattern: build-custom-level, optional GOAL source declarations, then custom-level-cgo; the level-load entry follows the same structure as the proposed Frontier registration.
- The proposed level identifiers are frontier, FRONTIER, ffr, FRONTIER.DGO and index #x129. The index was available in the inspected source snapshot where test-zone uses #x128; always recheck against the user's local checkout.
- tools/prepare_frontier.py performs a complete preflight before writing anything, refuses partial registrations and mismatched destination assets, supports a read-only --check mode, and now rejects unverified texture/model/art-group/region/actor dependencies and malformed DGO packaging.
- Regression tests cover clean preflight, optional asset dependency rejection, malformed DGO packaging, partial registration rejection, occupied level index rejection, mismatched asset refusal, backup creation, successful staging and idempotent re-check.

## Proposed identifiers (recheck against the exact local source revision)
- GOAL level symbol / long name: frontier
- ISO name: FRONTIER
- Nickname: ffr
- DGO filename: FRONTIER.DGO
- Actor base ID: 200 (dormant; no actors yet)
- Region base ID: 100 (dormant; no regions yet)
- Proposed level-load index: 0x129

## Latest geometry clearance hardening
- Platform top placement now samples each footprint at 17×17 points and adds a 0.05-unit clearance margin above the sampled terrain. The regression test independently samples at 41×41 points to catch narrow terrain peaks missed by the generator's placement grid.
- This is still a sampled geometric guarantee, not a continuous proof or an in-game collision result.

## Latest staging-helper hardening
- Commit `ce65407` adds explicit guards for the geometry-only milestone and regression tests for unexpected texture dependencies and malformed DGO packaging. The branch update succeeded; GitHub currently reports no Actions run for this exact commit, so these new tests are not yet marked as passed.
- The staging helper now explicitly enforces the geometry-only milestone: `double_sided_collide` must be false; actors, actor groups and region trees must be empty; `textures`, `custom_models` and `art_groups` must be empty; and `frontier.gd` must package exactly one `frontier.go` in `FRONTIER.DGO`.
- Added regression coverage for forbidden texture dependencies and invalid DGO contents. These checks are local source-level tests and must pass in CI before being considered verified.

## Remaining validation checklist
- [x] Run GitHub Actions on the previous generator/staging baseline: run `48105481296` for code commit `bb9cc42` completed successfully.
- [ ] Run GitHub Actions for the latest staging-helper/descriptor validation changes; no run is currently visible for the API-created commits, so these checks remain pending CI confirmation.
- [ ] Run the actual OpenGOAL level builder against the descriptor and GLB (still requires the matching local toolchain; upstream source inspection is not a build).
- [ ] Compile the generated level object and DGO with the matching Jak 3 toolchain.
- [ ] Load frontier-start in Jak 3 and verify spawn, camera, collision, visibility and stability.
- [ ] Tune platform dimensions and jumps using in-game movement tests.
- [ ] Add a checkpoint and one collectible only after level loading and actor integration are verified.
- [ ] Add original environment art and story/gameplay content after the technical slice is stable.

## Important limitation
The project is not yet compiled, playable, or installable. GitHub Actions validates source helper behavior and asset structure; it does not execute the OpenGOAL level builder, generate the DGO with the real toolchain, or launch Jak 3. Those steps require the user's local OpenGOAL jak-project checkout, compiler and game installation.
