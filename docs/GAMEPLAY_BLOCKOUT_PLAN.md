# Forgotten Frontier – Gameplay Blockout Plan

## Purpose

This document turns the terrain blockout into a traversal prototype plan. It is a design specification, not a claim that the routes or collision have been implemented or tested in-game.

## Coordinate convention

- X increases east; Z increases south; Y is elevation.
- The current terrain footprint is approximately X/Z = -80…+80.
- The terrain mesh is still a single low-density ground surface. Its six named areas are layout anchors, not separate gameplay zones.

## Traversal spaces

| Space | Approximate anchor | Intended role | Traversal requirement |
|---|---:|---|---|
| Western approach | (-65, 0, 0) | Entry and orientation | Broad, safe ground |
| Western rise | (-45, 2, 15) | First optional elevation gain | Low stepped ledges; no long sheer face |
| North ridge | (-20, 3, -45) | Landmark and sightline | Walkable crest with a readable silhouette |
| Central basin | (0, -1, 0) | Main route junction | Wide floor and clear route readability |
| Eastern saddle | (22, -1, 8) | Narrow route through the shelf | Traversable pass; avoid a collision bottleneck |
| Eastern shelf | (60, 7, 0) | Destination overlook | Staged ascent and a safe landing area |

Coordinates are approximate design anchors inferred from the current procedural terrain shape. They must be adjusted after viewing the level in the OpenGOAL runtime.

## Route graph

1. **Primary route:** western approach → central basin → eastern saddle → eastern shelf.
2. **Optional high route:** western approach → western rise → north ridge → eastern shelf.
3. **Return route:** eastern shelf → eastern saddle → central basin → western approach.

The high route should be a shortcut / exploration reward, not a mandatory jump sequence. Each ascent needs intermediate resting platforms and a visible next handhold or landing.

## Geometry implementation order

1. Keep the terrain ground mesh low density and continuous.
2. Add broad, low stepped platforms as separate geometry islands; avoid turning every decorative rock into collision.
3. Add a small number of climbable / jumpable ledges only after checking Jak 3 movement distances in-game.
4. Add non-colliding visual dressing only after the OpenGOAL glTF extras schema is confirmed from the exact extractor source.
5. Keep each collision island comfortably below the documented 255-vertex limit for custom collide-meshes if that actor-based collision path is used. This limit is specific to those generated collide-mesh objects, not a blanket limit for all terrain triangles.

## Collision and performance constraints

- The current level builder extracts collision from mesh primitives by default; decorative geometry must not be added casually to the same collision path.
- Keep the terrain and platforms deliberately low-poly while the collision path is being validated.
- Do not use dense sculpted terrain or many tiny collision meshes as a substitute for authored traversal surfaces.
- The OpenGOAL custom-level guide warns that excessive collision triangle density can exceed Jak's collision limits and cause ignored collision or crashes.
- For custom actor collision meshes, OpenGOAL documentation specifies a 255-vertex ceiling per generated collide-mesh; verify the exported vertex count, since glTF export can split vertices.

## Acceptance checks for the next playable prototype

- The level builder produces the generated level object without errors.
- Jak spawns on the western approach with a stable camera.
- The primary route is traversable without unintended collision seams.
- The western rise and north ridge can be reached with ordinary Jak 3 movement.
- The eastern shelf can be reached by the intended route and has a safe landing.
- No decorative-only mesh blocks movement.
- Collision remains stable during repeated jumps, falls and respawns.

## Explicitly not implemented yet

- No platforms or ledges have been added to the GLB by this document.
- No climbable surfaces, actors, checkpoints, collectibles or GOAL interactions exist yet.
- No route has been verified in-game. The acceptance checks above are future test criteria.
