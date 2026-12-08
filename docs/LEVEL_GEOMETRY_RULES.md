# Forgotten Frontier – geometry and collision rules

This note records constraints confirmed in the current OpenGOAL Jak 3 level builder and glTF mesh extractor. It is a working guide for original Blender/glTF assets, not a substitute for running the builder.

## Confirmed from the OpenGOAL source

- The Jak 3 builder loads the level mesh as a binary glTF file (`.glb`) from the `gltf_file` path.
- The mesh extractor creates TFRAG, collision and TIE output from the glTF scene.
- Collision extraction walks every mesh primitive. A primitive is skipped only when its node or material extras explicitly set collision and ignore it. Therefore decorative geometry should not accidentally be left in the default collision path.
- Collision primitives must use triangle-list mode (`TRIANGLES`). The extractor reads their index buffers and positions, and uses vertex normals to detect suspicious face winding.
- When `automatic_wall_detection` is enabled, faces whose upward normal component falls below the cosine of `automatic_wall_angle` are tagged as walls.
- `double_sided_collide` duplicates collision faces with reversed winding; keep it disabled unless the level genuinely needs two-sided collision.
- The builder emits a warning if it finds no collision faces.
- The builder writes the GOAL object file separately from the PC-side level data. With `gen_fr3` enabled, it writes the PC level data under `out/<output_prefix>/fr3`; the custom DGO descriptor packages the generated `.go` object, not the FR3 file.
- Non-empty `textures` or `art_groups` make the builder locate and inspect the user's Jak 3 ISO. Keep those arrays empty for the first geometry-only test; add dependencies deliberately later.
- Empty `region_trees` are accepted. Add camera, target, water or other region trees only when the level actually defines regions.

## Practical authoring rules

1. Keep walkable ground and collision walls in explicit, clean triangle meshes.
2. Keep decorative props separate. Mark their collision as ignored using the OpenGOAL custom glTF extras convention before adding them to the scene.
3. Apply transforms and triangulate meshes before export; use consistent face winding and valid normals.
4. Keep the first pass vertex-colored and texture-free so the geometry pipeline can be tested without retail texture dependencies.
5. Build in small chunks and run the actual OpenGOAL builder after each major geometry change.
6. In-game, test floor seams, wall boundaries, slopes, ledges and collision from both approach directions.

## Current blockout

The committed GLB currently contains one indexed triangle primitive with 225 vertices and 600 indices (200 triangles): an 81-vertex 9×9 terrain grid plus six low-profile box platforms (24 vertices and 36 indices each). It spans X/Z from -80 to +80 and has a raised eastern shelf, a shallow pass through that shelf, and gentle basin/ridge elevation changes. It remains deliberately texture-free and has no separate props or gameplay actors. The mesh can be regenerated with `python tools/generate_frontier_blockout.py`. The repository validator checks GLB container and accessor bounds, actual index values, finite positions/colors, unit normals, duplicate/degenerate triangles, and winding/normal consistency; it does not execute OpenGOAL's mesh extractor or prove collision behavior in-game.

## Source files inspected

- `goalc/build_level/jak3/build_level.cpp`
- `goalc/build_level/common/gltf_mesh_extract.h`
- `goalc/build_level/common/gltf_mesh_extract.cpp`
- `goalc/build_level/jak3/Region.cpp`

The upstream source is available in the OpenGOAL project repository: https://github.com/open-goal/jak-project


## Upstream extractor audit (snapshot, not local build verification)

Inspected upstream source revision: `open-goal/jak-project` commit `acf0c39262c03b9df5f4e2b7ff377c593cd2ae88`.

- `goalc/build_level/jak3/build_level.cpp` parses the descriptor with `parse_commented_json`, reads `actors`, and only builds actor groups or regions when their corresponding JSON collections are non-empty.
- The builder always extracts TFRAG and collision from the glTF scene. Empty `textures`, `art_groups`, and `custom_models` keep the optional ISO/decompiler and custom-model paths out of this first build.
- `goalc/build_level/common/gltf_mesh_extract.cpp` treats collision as enabled unless node extras or material extras explicitly set `set_collision` with `ignore`. With the current GLB's one primitive and no collision extras, the terrain and all six platform boxes are all collision geometry.
- The render extractor skips nodes/materials marked `set_invisible`, but the collision extractor does not use that flag. Decorative geometry must therefore opt out of collision explicitly; visibility flags alone do not make it non-colliding.
- The extractor uses triangle-list primitives and evaluates collision face orientation against vertex normals. Keep winding and normals consistent and retain the structural validator.
- Automatic wall detection classifies faces whose upward normal component is below the cosine of `automatic_wall_angle`. With the current 45-degree setting, steep platform sides and underside faces are classified as walls.

This audit reduces uncertainty about the upstream implementation. It does not prove compatibility with the user's local OpenGOAL checkout, nor does it replace running the real level builder and game.
