# Jak 4: Legacy of the Dark Makers

> Fan-made, non-commercial continuation concept for the Jak and Daxter series. This document records the selected creative direction; it is not an official PlayStation or Naughty Dog project.

## Project identity

- Working title: **Jak 4: Legacy of the Dark Makers**
- Technical base: OpenGOAL / Jak 3 custom-level pipeline
- Visual direction: classic Jak 3 art direction, expanded with original geometry and environments
- Structure: direct narrative continuation of Jak 3
- Initial playable target: Forgotten Frontier, a new explorable region
- Core cast: Jak, Daxter, Keira, and Samos
- Main theme: the past is not truly dead

## Canon and continuity guardrails

1. Preserve the ending and established events of Jak 3; do not erase or reboot the original trilogy.
2. Keep Jak and Daxter as the central duo. Keira and Samos remain important supporting characters.
3. Treat the Dark Makers as a threat whose full history and fate remain unresolved.
4. Keep the tone adventurous, mysterious, occasionally humorous, and consistent with the original series.
5. New lore must build on the Precursors, Eco, Mar, and the Dark Makers rather than replacing them.
6. All new characters, locations, dialogue, models, textures, music, and code created for this fan project must be original or appropriately licensed.

## High-level premise

Several months after the battle in Jak 3, Haven City is rebuilding. Keira detects an anomalous transmission from beyond the known territories. It combines Dark Eco, Light Eco, and an unknown energy signature.

When Jak touches the device receiving the signal, he experiences a vision of an enormous city suspended in space, surrounded by mechanical structures resembling Dark Maker technology. A voice addresses him:

> “The keeper has returned. The key is still alive.”

Jak, Daxter, and Keira follow the signal to an ancient Precursor installation. There they discover evidence that the Dark Makers were a faction of Precursors who transformed themselves in an attempt to control Dark Eco. Their first architect, Aeternus, was not destroyed: it remains imprisoned in an artificial dimension and is trying to return.

## Main antagonist: Aeternus

Aeternus is an ancient Dark Maker architect and the principal antagonist of this story. Its objective is not simple destruction. It intends to remove biological life and rebuild the world under a supposedly perfect order controlled by Dark Eco.

Aeternus must be introduced gradually through environmental evidence, transmissions, and encounters before its physical manifestation. Its motivations should be understandable without making its actions morally acceptable.

## Supporting mystery: Mar and the Eco network

The story reveals that Mar was more than a liberator of Haven City. He was entrusted with a device capable of regulating the planet-wide flow of Eco. He hid its access keys to prevent any one faction from controlling it.

Jak's connection to both Dark Eco and Light Eco makes him capable of activating the device, but this should be a burden and a source of difficult choices—not an effortless power upgrade.

Daxter's transformation and unusual reactions to Precursor technology form a secondary mystery. Keep this thread character-driven and humorous as well as mysterious; do not resolve it in a way that sidelines Daxter.

## Story structure

### Prologue — A signal from the unknown
Haven City is rebuilding. Keira detects the anomalous transmission. Jak experiences the vision. The trio departs to find its source.

### Act I — The awakening
The heroes discover an ancient Precursor installation and meet Orin, a dormant guardian. Orin identifies Jak as connected to Mar's legacy and warns that the Dark Makers' history is incomplete.

### Act II — The forgotten world
The signal leads through six connected regions:
1. **Vharos Wastes** — desert ruins, canyons, buried cities, and old installations.
2. **Eryndor Forest** — an ecosystem altered by Dark Eco.
3. **Aethel City** — a partly functioning Precursor metropolis.
4. **Shattered Isles** — floating islands and gravity-altering structures.
5. **Zero Complex** — a subterranean facility built to contain Dark Eco.
6. **The Nexus** — an artificial dimension connecting the known world to the Dark Makers' territory.

Haven City experiences escalating Eco anomalies while the heroes learn what Mar concealed and what Aeternus is attempting to open.

### Act III — The legacy
Aeternus manifests and begins imposing its order. Jak must learn to balance Light Eco and Dark Eco without being controlled by either. The final confrontation takes place in the Nexus.

Jak destroys Aeternus's core, but its final warning reveals that the Dark Makers were themselves trying to survive a greater unknown force. This is a sequel hook, not a cliffhanger that invalidates the victory.

## Gameplay pillars

- Responsive Jak 3-style platforming, traversal, combat, and vehicle handling.
- Morph Gun remains central and should be expanded through meaningful, readable upgrades.
- Dark Jak and Light Jak return with distinct traversal and combat uses.
- Exploration rewards, environmental puzzles, dungeons, and large boss encounters.
- Daxter remains present and receives dedicated playable or interactive sequences where technically feasible.
- Six large regions are the long-term vision; the first milestone is one compact, fully traversable region.

## Initial playable milestone: Forgotten Frontier

Forgotten Frontier is the first technical and gameplay slice, not yet a claim that all six regions exist.

The current prototype defines:
- Western approach as the player entry.
- Central basin as the main route junction.
- Eastern saddle as the primary route bottleneck.
- Eastern shelf as the first destination overlook.
- Western rise and north ridge as an optional high route.

The existing terrain GLB is only a technical ground blockout. Platforms, props, actors, checkpoints, collectibles, GOAL interactions, and in-game collision validation remain future work.

## Production milestones

1. **M0 — Source and toolchain validation:** stage the level in a matching Jak 3 source checkout; run the OpenGOAL level builder and compiler.
2. **M1 — First boot:** load Forgotten Frontier in Jak 3; verify spawn, camera, floor collision, and stability.
3. **M2 — Traversal blockout:** add primary and optional routes, platforms, walls, safe landings, and a return route.
4. **M3 — Gameplay slice:** add a checkpoint, one collectible, one simple interaction, and one enemy only after actor integration is verified.
5. **M4 — Visual pass:** original art assets in the classic Jak 3 visual language; keep decorative geometry out of collision.
6. **M5 — Story slice:** implement the opening signal sequence using feasible in-engine dialogue and scripted events.
7. **M6 — Expansion:** add further regions and story content only after the first slice is playable and repeatable.

## Current technical truth (reconciled 2026-12-12)

The repository contains an early custom-level prototype and an original, structurally validated GLB blockout. The project owner reported a successful local OpenGOAL Jak 3 mod-base build on 2026-12-08: the compiler reported all 1,167 targets built, and the owner verified the generated `frontier.go`, `frontier.fr3`, and `FRONTIER.DGO` files on their Windows machine. This is owner-reported local build evidence; the compiler, generated outputs, and diagnostic log are not stored in this repository.

GitHub Actions run [48741880618](https://github.com/ImpactSpine/jak-3-/actions/runs/48741880618) completed successfully on 2026-12-11. It validates repository-side Python/tooling, deterministic GLB generation, GLB/descriptor structure, story data, and Launcher catalog gates. It does **not** run the OpenGOAL level builder, compile the game, generate a DGO, or launch Jak 3.

The level has **not** been cold-booted or loaded in Jak 3. Spawn height, camera, rendered terrain, collision contacts, traversal, falling, and respawn remain unverified. Therefore the project is locally build-verified but **not yet verified playable or installable**. The next acceptance milestone is an in-game load of `frontier-start` on the owner's matching OpenGOAL Launcher/Jak 3 installation, followed by the primary traversal and respawn checks.

## Fan-project and asset policy

This is an unofficial fan-made project. Do not redistribute retail game archives, extracted proprietary models, textures, audio, or executable files. Use the user's legally obtained game installation for local testing, and create original or properly licensed assets for any shared project files.
