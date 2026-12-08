# Forgotten Frontier: separate Jak 3 mod-base bootstrap

This helper clones a pinned Jak 3 OpenGOAL modding base into a **new directory**, then stages the original Forgotten Frontier level assets and guarded source registrations into that checkout.

## Requirements

- Git installed and available on PATH.
- Python 3.10 or newer.
- Network access to GitHub.
- A separate, legally obtained Jak 3 installation/ISO for the later local OpenGOAL extraction/build workflow.

## Bootstrap

Run this from the root of the Forgotten Frontier repository:

```bash
python tools/bootstrap_frontier_mod_base.py ../forgotten-frontier-mod-base
```

The destination must not already exist. The script pins the base to commit `693a6e9a6808d9585e71016584f691b73401f0b3` from `whozghiar/jak-project` (`master-dev`), verifies the checked-out SHA, and invokes `tools/prepare_frontier.py` to stage the level. It does not initialize optional knowledge-base submodules.

For a cloned checkout without applying changes:

```bash
python tools/bootstrap_frontier_mod_base.py ../forgotten-frontier-mod-base --check-only
```

## After bootstrap

Use `docs/FIRST_BOOT_JAK3.md` in this source repository for the build and first in-game test. Since bootstrap already stages the assets and source registrations, skip the manual copy/registration steps there and continue at **Build**. The next steps require the local OpenGOAL toolchain and the user's own Jak 3 game data; GitHub CI cannot replace them.

This script does not build a Launcher ZIP, publish a release, or make the mod installable yet. The Launcher catalog remains a draft until a real package is built and clean-installed.
