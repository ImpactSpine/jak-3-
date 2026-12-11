# Forgotten Frontier — Blockout V2

## Purpose

V2 replaces the very sparse first terrain pass with a recognizable, still deliberately simple exploration space. The geometry is intended to be easier to diagnose in OpenGOAL than the previous thin cylindrical prop experiment.

## Generated layout

- Continuous 13 × 13 terrain heightfield across the existing 160 × 160-unit footprint.
- The six broad rectangular traversal slabs remain.
- A western ruin landmark uses four substantial rectangular pillars (5 × 5 units, 8 units high).
- One isolated low rectangular wall gives the ruin a readable silhouette.
- All architectural pieces are closed rectangular prisms with flat-shaded face vertices.
- No cylinders, cones, bevels, intersecting lintels or decorative inner faces are generated.

The pillars are separate closed boxes placed above the sampled terrain surface. The wall is deliberately kept away from the existing traversal slabs. The generator emits one indexed triangle primitive; all of its geometry participates in collision by default in the audited OpenGOAL extractor.

## Geometry counts

The deterministic generator is expected to emit:
- 433 vertices: 169 terrain vertices, 144 platform vertices, 96 pillar vertices and 24 wall vertices.
- 1,260 indices / 420 triangles.
- One glTF mesh primitive.

These counts are structural expectations, not proof of correct collision behavior in-game.

## Build and acceptance

From the repository root:

```powershell
python .\tools\generate_frontier_blockout.py
python .\tools\validate_level_assets.py
python -m unittest discover -s tests -v
```

Then copy/stage the generated `custom_assets/jak3/levels/frontier/frontier.glb` into the active OpenGOAL mod-base using the existing project workflow, rebuild the level and test in Jak 3.

Runtime acceptance is unchanged: verify spawn/camera, walk around all four pillars, press against every side, jump onto nearby slabs, traverse the saddle and repeat after a respawn. A passing generator test or OpenGOAL build is not an in-game collision pass.
