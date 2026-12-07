# OpenGOAL Jak 3 custom-level reference

Reference implementation: `open-goal/jak-project/custom_assets/jak3/levels/test-zone/`

Files inspected:
- `test-zone.jsonc`: level build description; refers to `test-zone2.glb`, a custom actor, a texture and region/actor data.
- `testzone.gd`: DGO descriptor named `TSZ.DGO`; includes `yakow-ag.go`, `test-zone-obs.o`, `test-actor-ag.go`, and `test-zone.go`.
- `test-zone-obs.gc`: local companion source supplied for inspection.

Upstream source links:
- https://github.com/open-goal/jak-project/blob/master/custom_assets/jak3/levels/test-zone/test-zone.jsonc
- https://github.com/open-goal/jak-project/blob/master/custom_assets/jak3/levels/test-zone/testzone.gd
- https://github.com/open-goal/jak-project/blob/master/goal_src/jak3/levels/test-zone/test-zone-obs.gc

Important: the upstream test-zone sample is a reference, not a clean template. It contains test actors, water regions, texture dependencies and art-group dependencies. Forgotten Frontier must declare only resources that are included and supported.
