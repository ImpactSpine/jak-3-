# Forgotten Frontier — Traversal Blockout V1

## Scope

V1 adds a first-pass traversal layout to the existing terrain generator. It is intentionally a collision-first blockout, not final environment art.

## Geometry generated

The generator keeps the 9×9 terrain grid and adds six broad, low-profile stone platforms as separate face-shaded geometry within the same triangle primitive:

| Platform | Approximate anchor (X, Z) | Intended route |
|---|---:|---|
| West rise step A | (-48, 18) | Optional western ascent |
| West rise step B | (-35, 0) | Optional western ascent |
| North ridge ledge | (-20, -42) | Optional high route |
| Saddle step | (22, 8) | Primary route |
| Shelf landing | (60, -2) | Primary route |
| Eastern overlook | (65, -16) | Destination landing |

The slabs use original vertex colors and generated flat face normals. Their underside is now placed at or above the highest terrain sample beneath each slab, avoiding obvious terrain intersections on sloped ground. The saddle step was shifted west into the lower pass, and the shelf landing was moved east onto the flatter upper shelf. No retail models, textures, or other extracted game assets are used.

## Regeneration

From the repository root:

```bash
python tools/generate_frontier_blockout.py
python tools/validate_level_assets.py
```

The generated file is `custom_assets/jak3/levels/frontier/frontier.glb`.

## Important limitations

- The six platforms are geometric stepping surfaces, not verified Jak jump targets. Their 5×5 sampled footprint clearance is covered by generator regression tests, but the OpenGOAL collision extractor and in-game contacts remain untested.
- They are included in the same mesh primitive as the terrain; the current OpenGOAL extractor treats mesh primitives as collision by default.
- No decorative-only geometry, actors, checkpoints, collectibles, enemies, or GOAL interactions are included.
- The generator's structural output check does not prove that the OpenGOAL level builder accepts the GLB.
- In-game testing must confirm platform height, collision seams, approach direction, jump reach, camera behavior, and respawn stability.

## Acceptance criteria

1. The generated GLB passes `validate_level_assets.py`.
2. The actual OpenGOAL level builder generates the level object and DGO without errors.
3. Jak can traverse the western approach, central basin, saddle step, shelf landing, and overlook.
4. The optional western rise and north ridge route can be reached with ordinary Jak 3 movement.
5. No platform creates an unintended collision wall, snag, or fall-through.
6. Repeated jumps and respawns remain stable.


## Collision implementation note

The upstream Jak 3 extractor snapshot inspected for this iteration confirms that every primitive participates in collision by default. The current single primitive intentionally combines terrain and the six platform slabs, so all of their top, side and underside faces are collision surfaces. Automatic wall detection classifies steep faces as walls. Do not add decorative meshes to this primitive without a deliberate collision decision. In particular, `set_invisible` only suppresses rendering in the inspected TFRAG path; it does not suppress collision. Use the extractor's explicit collision-ignore extras convention for future non-colliding geometry, and validate it against the exact local source revision before relying on it.
