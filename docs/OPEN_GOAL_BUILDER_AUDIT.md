# OpenGOAL Jak 3 custom-level builder audit

## Scope and source revision

This is a static source audit of the upstream OpenGOAL Jak 3 custom-level pipeline, not a local build report.

Inspected revision: [open-goal/jak-project commit acf0c39262c03b9df5f4e2b7ff377c593cd2ae88](https://github.com/open-goal/jak-project/commit/acf0c39262c03b9df5f4e2b7ff377c593cd2ae88), dated 2026-11-28.

Files inspected:
- `goalc/build_level/jak3/build_level.cpp`
- `goalc/build_level/common/gltf_mesh_extract.cpp`
- `goalc/build_level/common/gltf_mesh_extract.h`
- `custom_assets/jak3/levels/test-zone/test-zone.jsonc`
- `custom_assets/jak3/levels/test-zone/testzone.gd`

## Findings relevant to Forgotten Frontier

### Descriptor parsing and required fields

- The builder parses the level descriptor with `parse_commented_json`, so JSONC comments are accepted by the upstream parser. The project's current descriptor is also valid strict JSON.
- It reads `gltf_file`, `double_sided_collide`, `long_name`, `nickname`, and `actors`.
- `actors` is accessed as a required field. The current descriptor includes an empty array, which is correct for the first prototype.
- Actor groups and region trees are only constructed when their collections are non-empty. Empty `actor_groups` and `region_trees` are therefore compatible with this inspected builder snapshot.

### Geometry and collision

- The builder calls the glTF extractor, then creates the level TFRAG from the extracted mesh and creates collision data from extracted collision faces.
- The collision extractor visits every mesh primitive by default.
- Collision can be opted out through node or material extras using `set_collision` and `ignore`. The current GLB has no collision-ignore extras, so its complete terrain/platform primitive is intended to collide.
- The render/TFRAG extractor honors `set_invisible`, but the collision extractor does not check that flag. A hidden decorative object can still collide.
- Collision primitives must use triangle-list mode. The extractor compares face orientation with vertex normals and can flip suspiciously oriented faces.
- With `automatic_wall_detection` enabled, faces with an upward normal component below the configured angle threshold are classified as walls.

### Optional dependencies

- The builder's ISO lookup/decompiler path is entered when `textures` or `art_groups` are non-empty and PC level data is being generated.
- Custom model insertion is a separate path activated by non-empty `custom_models`.
- The current descriptor leaves these collections empty, minimizing dependencies for the initial geometry-only build.

### DGO packaging

The test-zone reference uses a DGO descriptor that names the generated level object (and any explicitly needed actor/model objects). Forgotten Frontier's `frontier.gd` currently packages only `frontier.go`, consistent with its actor-free and custom-model-free prototype.

## Consequences for future work

1. Keep the current terrain/platform mesh collision-first until the first runtime test.
2. Do not append decorative meshes to the collision primitive without setting and validating their collision behavior.
3. Do not use `set_invisible` as a substitute for disabling collision.
4. Keep texture, art-group and custom-model dependencies empty until the base level successfully builds.
5. Recheck all findings against the exact OpenGOAL source revision installed by the user before changing the staging procedure or DGO contents.

## What this audit does not prove

It does not prove that the local compiler accepts the level descriptor, that `frontier.go` or `FRONTIER.DGO` can be generated, or that Jak 3 loads the level. Those remain local-toolchain and runtime acceptance tests.


## Level-load index allocation

In the inspected upstream `goal_src/jak3/engine/level/level-info.gc`, the preserved custom `test-zone` entry uses `#x128`; the active level definitions inspected through the end of the file do not allocate `#x129`. Forgotten Frontier proposes `#x129`, but the staging helper must still check the user's exact local checkout before editing it. This is a source-snapshot finding, not a guarantee about another Launcher revision.

## Exact project macro contract

The inspected Jak 3 `project-lib.gp` at the same upstream revision defines the relevant macros as follows:

- `build-custom-level "frontier"` resolves the descriptor to `custom_assets/jak3/levels/frontier/frontier.jsonc` and declares the generated object at `$OUT/obj/frontier.go`.
- `custom-level-cgo "FRONTIER.DGO" "frontier/frontier.gd"` resolves the DGO descriptor under `custom_assets/jak3/levels/` and declares the archive at `$OUT/iso/FRONTIER.DGO`.
- The DGO descriptor therefore needs to name `frontier.go`, exactly as the current `frontier.gd` does.

This confirms that the current folder layout, build macro, DGO descriptor path, generated object name, and archive name are mutually consistent with the inspected upstream macro definitions. It is still a static compatibility check: the actual `build-level3` and `dgo` tools have not been run against this project.

The staging helper was hardened to ignore commented-out GOAL registrations and to insert only at a unique active anchor. Its anchor replacement preserves source offsets while masking comments, which also supports the multi-line `PC_PORT` anchor in `level-info.gc`.
