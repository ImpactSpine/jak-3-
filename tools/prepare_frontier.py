#!/usr/bin/env python3
"""Safely stage Forgotten Frontier into an OpenGOAL Jak 3 source checkout."""
from __future__ import annotations

import argparse
import filecmp
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE_ASSETS = ROOT / "custom_assets/jak3/levels/frontier"
GAME_GP = Path("goal_src/jak3/game.gp")
LEVEL_INFO = Path("goal_src/jak3/engine/level/level-info.gc")
GAME_ANCHOR = '(custom-level-cgo "TSZ.DGO" "test-zone/testzone.gd")'
LEVEL_ANCHOR = "(#when PC_PORT\\n  (cons! *level-load-list* 'test-zone)\\n  )"
GAME_INSERT = '\\n\\n;; Forgotten Frontier custom level\\n(build-custom-level "frontier")\\n(custom-level-cgo "FRONTIER.DGO" "frontier/frontier.gd")'


def backup(path: Path) -> None:
    backup_path = path.with_suffix(path.suffix + ".forgotten-frontier.bak")
    if not backup_path.exists():
        shutil.copy2(path, backup_path)
        print(f"Backup: {backup_path}")


def copy_assets(project: Path) -> None:
    destination = project / "custom_assets/jak3/levels/frontier"
    if destination.exists():
        same = all((destination / p.name).is_file() and filecmp.cmp(p, destination / p.name, shallow=False)
                   for p in SOURCE_ASSETS.iterdir() if p.is_file())
        if not same:
            raise SystemExit(f"Refusing to overwrite different existing assets: {destination}")
        print(f"Assets already staged: {destination}")
        return
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(SOURCE_ASSETS, destination)
    print(f"Copied assets: {destination}")


def patch_game_gp(project: Path) -> None:
    path = project / GAME_GP
    text = path.read_text(encoding="utf-8")
    if '(build-custom-level "frontier")' in text or '(custom-level-cgo "FRONTIER.DGO"' in text:
        if '(build-custom-level "frontier")' in text and '(custom-level-cgo "FRONTIER.DGO" "frontier/frontier.gd")' in text:
            print("game.gp already contains the complete Frontier registration")
            return
        raise SystemExit("game.gp contains a partial Frontier registration; inspect it manually")
    if text.count(GAME_ANCHOR) != 1:
        raise SystemExit("Could not find exactly one Jak 3 test-zone DGO anchor in game.gp")
    backup(path)
    path.write_text(text.replace(GAME_ANCHOR, GAME_ANCHOR + GAME_INSERT, 1), encoding="utf-8")
    print(f"Patched: {path}")


def patch_level_info(project: Path) -> None:
    path = project / LEVEL_INFO
    text = path.read_text(encoding="utf-8")
    if "(define frontier" in text:
        print("level-info.gc already contains a Frontier definition")
        return
    if "#x129" in text:
        raise SystemExit("Level index #x129 is already used in this checkout; choose a different free index before applying")
    if text.count(LEVEL_ANCHOR) != 1:
        raise SystemExit("Could not find exactly one test-zone PC_PORT registration in level-info.gc")
    snippet = (ROOT / "patches/level-info-frontier.gc.txt").read_text(encoding="utf-8")
    backup(path)
    path.write_text(text.replace(LEVEL_ANCHOR, LEVEL_ANCHOR + "\\n\\n" + snippet, 1), encoding="utf-8")
    print(f"Patched: {path}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("jak_project", type=Path, help="Path to the OpenGOAL jak-project checkout")
    args = parser.parse_args()
    project = args.jak_project.expanduser().resolve()
    if not (project / GAME_GP).is_file() or not (project / LEVEL_INFO).is_file():
        raise SystemExit(f"Not a Jak 3 jak-project checkout: {project}")
    if not SOURCE_ASSETS.is_dir():
        raise SystemExit(f"Missing project assets: {SOURCE_ASSETS}")
    copy_assets(project)
    patch_game_gp(project)
    patch_level_info(project)
    print("\\nForgotten Frontier source integration staged.")
    print("Next: launch goalc for Jak 3 and run (mi). Then start gk in debug mode and choose Game > Continue > frontier-start.")
    print("This script does not compile or launch the game.")


if __name__ == "__main__":
    main()
