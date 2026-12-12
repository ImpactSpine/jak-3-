## Documentation truth alignment (2026-12-12)

Updated `docs/JAK4_LEGACY_OF_THE_DARK_MAKERS.md` so its current technical-truth section agrees with the owner-reported local OpenGOAL build evidence and this file's acceptance checklist. The design document now distinguishes the 2026-12-08 local build and generated artifacts from the 2026-12-11 GitHub Actions validation, and explicitly keeps in-game loading/traversal/respawn unverified. No game source, geometry, or generated proprietary game data changed in this documentation-only correction.

## Level-index preflight hardening (2026-12-11)

The staging helper now normalizes active `:index` literals before checking the reserved Frontier slot. Both GOAL hexadecimal notation (`#x129`) and decimal notation (`297`) represent the same value and are treated as collisions. When Frontier is already staged, preflight also requires exactly one active Frontier definition, exactly one index inside that definition, the expected value `#x129`, and no second level definition using that value. Comments and string literals remain excluded. This closes a gap where a decimal-form duplicate or a malformed pre-existing Frontier registration could pass the former hex-only, not-yet-staged check.

Regression coverage was added for decimal-equivalent collisions and duplicate indices when Frontier is already registered. These are source/tooling checks only; they do not rebuild OpenGOAL or verify the level in Jak 3. GitHub Actions run [48741880618](https://github.com/ImpactSpine/jak-3-/actions/runs/48741880618) completed successfully on 2026-12-11: helper syntax, safe-staging regression tests, deterministic GLB regeneration, GLB/descriptor validation, story-data validation, and Launcher catalog/release-gate validation all passed. This CI run does not compile OpenGOAL or launch Jak 3.

## Repository state reconciliation (2026-12-10)

The local OpenGOAL build reported above remains the latest build evidence. GitHub Actions run [48265535592](https://github.com/ImpactSpine/jak-3-/actions/runs/48265535592) on commit `2c07f63ec29914ebff816d71c289a4ef351895c4` completed successfully; this is repository CI only, not a second OpenGOAL build or an in-game test.

The older sections later in this file are a chronological engineering log. Where they say that OpenGOAL compilation, DGO generation, or local diagnostics are pending, those statements are historical and superseded by **Latest local OpenGOAL build validation** above. The current acceptance checklist at the top is authoritative: generated level artifacts are verified locally, but cold boot, level loading, collision traversal, and respawn remain unverified. No playable status is claimed.

# Forgotten Frontier – Development status

## Latest local OpenGOAL build validation (2026-12-09)

This section supersedes earlier statements below that described the local OpenGOAL builder/compiler/DGO work as pending. The results were reported by the project owner from their Windows machine on 2026-12-08; this repository does not contain the local Jak 3 installation, compiler executable, generated outputs, or diagnostic log.

- The owner built a fresh MSVC Release `goalc` executable from the pinned mod-base checkout after installing/configuring Visual Studio 2022 Build Tools and NASM. CMake configuration with `Release-windows-msvc` completed successfully; the `goalc` target subsequently compiled after correcting two diagnostics-instrumentation compile errors.
- The owner ran `(mi)` with the newly built compiler against the staged Jak 3 mod base. The compiler reported: `Successfully built all 1167 targets in 77.935s`.
- The build log shows the Frontier GLB extraction completed with 128 collision faces, one fragment, 81 vertices and 128 polygons. Collision hash construction, GOAL serialization, GOAL object writing, and FR3 serialization all reached their diagnostic completion checkpoints.
- The owner verified these generated outputs on disk: `out/jak3/obj/frontier.go` (8,224 bytes), `out/jak3/fr3/frontier.fr3` (4,190 bytes), and `out/jak3/iso/FRONTIER.DGO` (8,352 bytes). The DGO is emitted directly in the ISO output directory; a standalone `frontier.gd` output file is not expected.
- The temporary diagnostics installer was run successfully against the pinned mod-base checkout. The owner also retained a local FR3 output-directory creation fix in `goalc/build_level/common/build_level.cpp`; that local mod-base change is not part of this repository and must not be overwritten or assumed to be upstream.
- The owner inspected the staged `game.gp` and `level-info.gc` registrations. The latter uses `#x128` for test-zone and `#x129` for Frontier; the only active `:index #x129` occurrence found in that file was Frontier's own entry. Other raw `#x129` tokens elsewhere in GOAL source refer to unrelated data and are not level-index declarations.
- GitHub Actions run [48140326587](https://github.com/ImpactSpine/jak-3-/actions/runs/48140326587) for branch head `a6c33c7fe22d68f32870fc5dae7758553cd4ac7d` completed with conclusion `success`. This validates the repository workflow (Python syntax, unit tests, generated GLB validation, story data and Launcher catalog); it is not the local OpenGOAL build evidence described above.

### Current acceptance state

- [x] OpenGOAL level-builder/build-group execution via local `(mi)`.
- [x] Generated `frontier.go`, `frontier.fr3`, and `FRONTIER.DGO` verified on the owner's machine.
- [ ] Cold boot / in-game load of `frontier-start`.
- [ ] Verify spawn height, camera, rendered terrain, platform collision, traversal, falling and respawn stability in Jak 3.
- [ ] Only after runtime verification: add checkpoint/collectible and begin visual dressing.

**Playable status:** the level now builds and packages locally, but it is not yet verified playable. The next blocker is an in-game load and traversal test on the owner's OpenGOAL Launcher/Jak 3 installation. No runtime launch or gameplay verification was performed in this repository automation environment.

## Verified in this branch
- The upstream OpenGOAL Jak 3 builder and glTF extractor were re-inspected at `open-goal/jak-project` commit `acf0c39262c03b9df5f4e2b7ff377c593cd2ae88` (2026-11-28 snapshot). The exact user's local Launcher/toolchain revision is still unknown and must be checked before build.
- The inspected builder uses `parse_commented_json`, reads `actors` as a required field, and skips actor-group/region generation when those arrays/objects are empty.
- The inspected collision extractor processes every mesh primitive unless node/material extras explicitly set `set_collision` and `ignore`; the current GLB has no such extras, so the complete terrain/platform primitive participates in collision.
- `set_invisible` is checked by the TFRAG render extractor but not by the collision extractor. Future decorative meshes must explicitly opt out of collision; hiding them is not sufficient.
- Non-empty `textures` or `art_groups` trigger ISO lookup/decompilation in the inspected builder. The current empty dependency lists avoid that path for the first geometry-only build.
- Development is isolated on feature/forgotten-frontier; main is not modified.
- The level folder contains the JSON descriptor, DGO descriptor and original GLB blockout.
- The GLB is an original glTF 2.0 binary blockout: 9×9 terrain grid plus six low-profile platform boxes, 225 vertices and 200 triangles in one indexed primitive.
- The asset validator checks GLB chunk alignment, declared buffer length, bufferView/accessor bounds, index stream bounds, finite vertex attributes, normalized normals, triangle area, duplicate faces and winding/normal consistency. It also enforces the geometry-only descriptor contract so CI and local staging reject the same premature dependencies.
- The mesh is still collision-first technical blockout geometry. It has not been loaded through the OpenGOAL level builder.
- Empty region_trees, actors and actor_groups are intentional for this first prototype. The inspected Jak 3 builder accepts these empty structures.
- Upstream Jak 3 test-zone source confirms the custom-level registration pattern: build-custom-level, optional GOAL source declarations, then custom-level-cgo; the level-load entry follows the same structure as the proposed Frontier registration.
- The proposed level identifiers are frontier, FRONTIER, ffr, FRONTIER.DGO and index #x129. The audited upstream `level-info.gc` at commit `acf0c392` uses #x128 for test-zone and contains no active `:index #x129` entry. The staging helper checks the user's local checkout before applying the patch.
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

## Latest staging preflight hardening

- The index guard now strips GOAL comments and ignores index-like text inside quoted strings before checking `#x129`.
- Preflight detects active `game.gp` and `level-info.gc` registrations rather than accepting commented-out examples as real registrations.
- Anchor insertion masks comments without changing source offsets, then replaces exactly one active anchor. This is required because the level-info anchor spans multiple lines.
- Regression tests were added for quoted semicolons, escaped quotes, comment-only registrations/anchors, and insertion at active anchors when commented examples appear earlier in the file.
- The upstream `project-lib.gp` macro audit confirms the descriptor path `custom_assets/jak3/levels/frontier/frontier.jsonc`, generated object `$OUT/obj/frontier.go`, DGO descriptor path `custom_assets/jak3/levels/frontier/frontier.gd`, and archive `$OUT/iso/FRONTIER.DGO` agree with the current files.
- These are code changes and static source checks only. The new tests have not been executed in this environment, no current Actions run is visible, and the OpenGOAL builder/DGO tool/runtime remain untested.


## OpenGOAL Launcher distribution track

- The target distribution is a separate Launcher-managed Jak 3 mod, not an edit to the user's vanilla installation.
- The official Launcher requires a public Mod Source JSON catalog and real downloadable release archives. A catalog entry with no versions is only an external listing and cannot install the mod.
- The current repository is not yet a complete mod-base distribution and has no installable release archive. No placeholder installable version has been published.
- The detailed archive layout, release requirements and clean-install acceptance gates are documented in `docs/OPEN_GOAL_MOD_LAUNCHER_PACKAGING.md`.
- Remaining blocker: first compile and runtime verification of `frontier.go` and `FRONTIER.DGO`, followed by integration into a pinned Jak 3-compatible mod base.

## Corrected Launcher packaging reference (2026-12-08)
- Found and inspected `whozghiar/jak3-multiplayer`, a full Jak 3 OpenGOAL mod repository with a working Launcher catalog, Windows/Linux release bundles and a release workflow. This corrects the earlier incomplete conclusion that no Jak 3 mod-base reference had been found.
- Its release workflow builds the runtime/compiler/extractor and packages GOAL source, decompiler config, game assets, renderer shaders and custom assets into standalone platform archives; the user's own ISO remains the source of retail game data.
- Its release workflow is manually dispatched and owner-restricted. We must not assume we can trigger it from this repository or copy its binaries/assets.
- The current Forgotten Frontier repository remains a small prototype, not a full Jak 3 mod fork. The detailed integration plan is in `docs/JAK3_MOD_BASE_MIGRATION.md`.
- No Forgotten Frontier build, DGO, mod archive or Launcher install has yet been produced.
## Forgotten Frontier narrative slice (data prototype)
- Added `story/forgotten_frontier/prologue.json` with six original opening beats: arrival, Daxter reaction, Keira's Eco reading, the signal response, Daxter's reaction, and the eastern-ridge story hook.
- The beat sheet is explicitly marked `runtime_implemented: false` and each beat `design_only`; it is not yet played by the game. No dialogue/cutscene engine or save-profile implementation is claimed.
- Added a Python validator and regression tests for schema, unique IDs/order, the registered `frontier-start` entry point, and the runtime-status guard.
- GitHub Actions now runs the narrative validator and tests alongside the existing asset checks. CI execution remains pending until GitHub reports a run for this commit.

## Native Launcher page correction (2026-12-08)

- Audited the official Launcher's current card navigation. Normal mod cards route internally to the dedicated mod page; cards with non-null `externalLink` are explicitly rendered as external browser links.
- Added a draft Mod Source at `mod-source/index.json` for Jak 3, with author, description and tags, and intentionally omitted `externalLink`.
- The draft currently has an empty `versions` list. The Launcher will not expose it as an installable Jak 3 mod until at least one compatible platform release is available.
- Added `tools/validate_launcher_catalog.py` and tests. The regular check validates the draft; `--release` refuses to pass without a real HTTPS Windows archive URL. CI now runs the validator and the complete test suite.
- Latest CI run `48114199946` on commit `d109822eca93d76413db10c5d0c67e5f46008339` completed successfully.
- No release archive exists yet. The next blocking work is to integrate the level into a Jak 3-compatible OpenGOAL mod base, compile and test it, build a Windows archive, publish a release, then populate the catalog version and verify the install-to-dedicated-page flow in Launcher.
- Do not add the draft source to Launcher yet; doing so before a real release would create a non-installable or invisible listing, not the desired page.


## Pinned Jak 3 mod-base bootstrap (2026-12-08)

- Confirmed the clean technical base is `whozghiar/jak-project` on `master-dev`, pinned at `693a6e9a6808d9585e71016584f691b73401f0b3`; the related multiplayer repository is a derived mod, not the clean base.
- Added `tools/bootstrap_frontier_mod_base.py`, which shallow-clones and verifies the pinned revision in a new directory, then calls the guarded Frontier staging helper.
- Added tests for the pinned revision and no-overwrite behavior, and documented the bootstrap command in `docs/FIRST_BOOT_JAK3.md`.
- CI run `48114760255` passed, including the new bootstrap tests. The latest shallow-clone optimization and documentation changes are queued for the next CI run.
- Still blocked on a local OpenGOAL compile and cold-boot gameplay check. The Launcher catalog remains a non-installable draft until a verified Windows package can be produced and published from an ImpactSpine-owned mod repository.


## Temporary OpenGOAL build diagnostics (2026-12-08)

- Added a reversible diagnostics installer for the pinned local mod-base revision `693a6e9a6808d9585e71016584f691b73401f0b3`.
- Instrumentation targets only `goalc/build_level/jak3/build_level.cpp` and `goalc/build_level/collide/jak3/collide.cpp`; it logs durable checkpoints for GLTF extraction, collision fragment/hash construction, GOAL object serialization, file output, and FR3 generation.
- The diagnostics header flushes each record to `log/frontier-diagnostics.log`. C++ exceptions are logged and rethrown; the phase log still identifies the last checkpoint if the process exits without a C++ exception.
- The installer creates byte-for-byte backups and a SHA-256 manifest, refuses source revisions other than the pinned base, and includes a guarded `--remove` path. It intentionally does not touch the user's existing `goalc/build_level/common/build_level.cpp` FR3-directory fix.
- Added an optional Windows Error Reporting LocalDumps configuration for up to two full `goalc.exe` dumps, with a matching disable switch.
- Added `docs/FRONTIER_BUILD_DIAGNOSTICS.md` with installation, inspection, crash-dump and removal instructions.
- These files are committed, but the installer has not yet been executed against the user's local mod-base and the modified C++ has not been compiled. Actual diagnostic build validation remains pending on the user's machine.
