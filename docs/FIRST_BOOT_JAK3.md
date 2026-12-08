# First boot: build and load Forgotten Frontier (Jak 3)

This is the current manual integration procedure for the first runtime test. It copies only original project files from this repository and asks you to edit two GOAL source files. It does not modify or redistribute retail game data.


## 0. Create a separate Jak 3 mod-base checkout

From the root of the Forgotten Frontier repository, run:

```bash
python tools/bootstrap_frontier_mod_base.py ../forgotten-frontier-mod-base
```

This clones the pinned Jak 3 modding base into a new sibling directory and stages the original Frontier assets plus the guarded `game.gp` and `level-info.gc` registrations. It refuses to overwrite an existing destination. The source project and vanilla game installation are not changed.

For a read-only preflight after cloning, use:

```bash
python tools/prepare_frontier.py ../forgotten-frontier-mod-base --check
```

Then use the remaining sections of this guide from the source repository. Because bootstrap has already copied the level and applied both registrations, skip the manual copy and registration instructions in sections 1–3 and continue at **Build**. The bootstrap does not compile the project or create a Launcher archive.

## 1. Start from the matching OpenGOAL Jak 3 source tree

Use a working `jak-project` checkout that matches the OpenGOAL Launcher/toolchain version you use. Make a backup or separate git branch before editing.

Copy `custom_assets/jak3/levels/frontier/` into the same relative path in your OpenGOAL `jak-project` checkout. It must contain `frontier.jsonc`, `frontier.gd` and `frontier.glb`.

Do not copy original Jak 3 archives or extracted retail assets into this repository.

## 2. Register the custom-level build target

Open `goal_src/jak3/game.gp`. In the custom-level section, add these lines next to the existing Jak 3 test-zone entry:

```lisp
(build-custom-level "frontier")
(custom-level-cgo "FRONTIER.DGO" "frontier/frontier.gd")
```

The test-zone pattern in the supplied source archive uses the same macros. Do not remove or rename the test-zone entry.

## 3. Register the level and its first continue point

Open `goal_src/jak3/engine/level/level-info.gc`. Add the complete definition from `patches/level-info-frontier.gc.txt` alongside the existing test-zone definition.

The proposed index is `#x129`; the inspected source used by this project has test-zone at `#x128` and does not use `#x129`. Recheck that the index is still free in your checkout.

The first continue point is at `(0, 4, 0)`, with the camera one unit above it. This is provisional and may need adjustment after the first runtime load.

Important: keep `:ocean #f` for this first test.

## 4. Build

1. Close any already-running `goalc` compiler if you changed `game.gp`, or reload the project if your setup supports it.
2. Start the compiler for the Jak 3 project.
3. At the GOAL prompt, run:

```lisp
(mi)
```

4. Wait for the build to finish. Confirm that the custom-level build step generates the level object and DGO without errors.

The `(mi)` command is documented in the OpenGOAL custom-level workflow. A successful Python/CI GLB check is not a substitute for this build.

## 5. Load the level in Jak 3

1. Start the Jak 3 game executable in debug mode (`gk`).
2. In the compiler, connect to the running game with `(lt)` if your workflow requires a live compiler connection.
3. Open the in-game debug menu and navigate to **Game → Continue**.
4. Select `frontier-start`, the continue point registered in `level-info.gc`.

Do not rely on `(bg-custom 'frontier-vis)` for Jak 3: the similarly named helper in the current Jak 3 debug source is commented out. The documented direct `bg-custom` example is not enabled there.

## 6. First test checklist

- Does the build finish and produce the custom level object / DGO?
- Does `frontier-start` appear in the Continue menu?
- Does Jak spawn above the ground rather than below or inside it?
- Is the terrain visible?
- Can Jak stand, walk and jump without falling through?
- Are the raised eastern shelf and saddle collision surfaces behaving sensibly?
- Does leaving the level or restarting the game remain stable?

If the build fails, capture the first relevant compiler error and its file/line. If the game crashes during loading, capture debugger output and note whether it happens before or after selecting `frontier-start`.

## Current limitation

The repository does not include your local OpenGOAL installation, compiler, game executable or ISO, so the actual build and in-game launch cannot be executed from GitHub. This guide prepares the integration steps; runtime success must be confirmed on the machine with your Jak 3 setup.

## References

- OpenGOAL custom-level guide: https://opengoal.dev/docs/developing/custom_levels/your_first_level/
- Jak 3 custom-level source example: https://github.com/open-goal/jak-project/tree/master/custom_assets/jak3/levels/test-zone
- Jak 3 debug source (the `bg-custom` helper is commented out): https://github.com/open-goal/jak-project/blob/master/goal_src/jak3/pc/debug/default-menu-pc.gc


## Preflight scope and safety

The staging helper intentionally accepts only the first geometry-only milestone. It rejects non-empty `actors`, `actor_groups`, `region_trees`, `textures`, `custom_models` or `art_groups`, and requires `double_sided_collide=false`. It also verifies that `frontier.gd` packages the single generated `frontier.go` object into `FRONTIER.DGO`. This prevents a seemingly harmless descriptor edit from silently introducing unverified actor or ISO/decompiler dependencies before the first successful level build.
