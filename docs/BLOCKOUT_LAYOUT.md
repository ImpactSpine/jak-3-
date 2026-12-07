# Forgotten Frontier – first blockout layout

This is a coordinate guide for the current 160 × 160-unit terrain mesh. Coordinates are local glTF X/Y/Z; Y is elevation. It describes intended navigation beats, not final story content or tested player spawn points.

## Current terrain features

| Area | Approximate X/Z | Purpose in the blockout |
|---|---:|---|
| Western approach | X -70 to -45, Z 35 to 70 | Broad, relatively low approach area |
| Western mound | around (-50, 20) | First visible rise and route landmark |
| Northern ridge | around (-30, -40) | Secondary high ground and sightline break |
| Central basin | around (0, 0) | Low traversal space connecting the approaches |
| Eastern saddle | around (30, 8) | Deliberately lower pass through the eastern shelf |
| Eastern shelf | X 40 to 80 | Elevated destination area and later gameplay space |

## Suggested traversal order

1. Start in the western approach, pending actual camera/spawn tests.
2. Move around the western mound to reveal the central basin.
3. Cross the basin and use the northern ridge as a visual landmark.
4. Reach the eastern saddle and climb toward the raised shelf.
5. Add a return route later so the shelf is not a one-way dead end.

## Geometry constraints for the next pass

- The current heightfield is only 9 × 9 vertices. It is suitable for testing the level pipeline and broad silhouette, not detailed platforming.
- Before adding narrow ledges, stairs or precise jumps, increase local mesh density in those areas or author dedicated meshes.
- The current entire terrain primitive participates in collision by default. Keep decorative props out of this collision mesh.
- No actors, checkpoints, triggers, enemies, pickups, camera regions or mission scripting are defined yet.
- Do not use any of the suggested coordinates as final Jak spawn coordinates until the OpenGOAL build and in-game camera/collision behavior have been checked.

## Next geometry milestone

Create dedicated collision meshes for a short climbing route on the western mound and a controlled ascent from the eastern saddle to the shelf. Keep those meshes separate from decorative art so collision can be tuned without changing the visual terrain.
