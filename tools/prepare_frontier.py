#!/usr/bin/env python3
"""Safely stage Forgotten Frontier into an OpenGOAL Jak 3 source checkout."""
from __future__ import annotations

import argparse
import filecmp
import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE_ASSETS = ROOT / "custom_assets/jak3/levels/frontier"
GAME_GP = Path("goal_src/jak3/game.gp")
LEVEL_INFO = Path("goal_src/jak3/engine/level/level-info.gc")
GAME_ANCHOR = '(custom-level-cgo "TSZ.DGO" "test-zone/testzone.gd")'
LEVEL_ANCHOR = "(#when PC_PORT\n  (cons! *level-load-list* 'test-zone)\n  )"
BUILD_LINE = '(build-custom-level "frontier")'
DGO_LINE = '(custom-level-cgo "FRONTIER.DGO" "frontier/frontier.gd")'


def backup(path: Path) -> None:
    backup_path = path.with_suffix(path.suffix + ".forgotten-frontier.bak")
    if not backup_path.exists():
        shutil.copy2(path, backup_path)
        print(f"Backup: {backup_path}")


def strip_goal_comments(source: str) -> str:
    """Remove GOAL semicolon comments while preserving semicolons inside strings."""
    cleaned = []
    for line in source.splitlines(keepends=True):
        in_string = False
        escaped = False
        for index, char in enumerate(line):
            if escaped:
                escaped = False
                continue
            if in_string and char == "\\":
                escaped = True
                continue
            if char == '"':
                in_string = not in_string
                continue
            if char == ";" and not in_string:
                line = line[:index] + ("\n" if line.endswith("\n") else "")
                break
        cleaned.append(line)
    return "".join(cleaned)


def mask_goal_strings(source: str) -> str:
    """Blank GOAL string literals while preserving offsets and line breaks."""
    masked = list(source)
    in_string = False
    escaped = False
    for index, char in enumerate(source):
        if in_string:
            if char not in "\r\n":
                masked[index] = " "
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                in_string = False
        elif char == '"':
            masked[index] = " "
            in_string = True
    return "".join(masked)


def replace_active_anchor(source: str, anchor: str, insertion: str) -> str:
    """Insert after exactly one active anchor, never an occurrence in a comment."""
    masked = list(source)
    offset = 0
    for line in source.splitlines(keepends=True):
        in_string = False
        escaped = False
        for index, char in enumerate(line):
            if escaped:
                escaped = False
                continue
            if in_string and char == "\\":
                escaped = True
                continue
            if char == '"':
                in_string = not in_string
                continue
            if char == ";" and not in_string:
                for mask_index in range(offset + index, offset + len(line)):
                    if masked[mask_index] not in "\r\n":
                        masked[mask_index] = " "
                break
        offset += len(line)
    active_source = "".join(masked)
    positions = [match.start() for match in re.finditer(re.escape(anchor), active_source)]
    if len(positions) != 1:
        raise SystemExit(f"Expected exactly one active anchor {anchor!r}; found {len(positions)}")
    position = positions[0]
    return source[:position] + anchor + insertion + source[position + len(anchor):]


def validate_project_assets() -> None:
    descriptor = SOURCE_ASSETS / "frontier.jsonc"
    dgo = SOURCE_ASSETS / "frontier.gd"
    mesh = SOURCE_ASSETS / "frontier.glb"
    for path in (descriptor, dgo, mesh):
        if not path.is_file():
            raise SystemExit(f"Missing required Forgotten Frontier asset: {path}")
    try:
        data = json.loads(descriptor.read_text(encoding="utf-8"))
    except Exception as exc:
        raise SystemExit(f"frontier.jsonc must be strict JSON (comments are not currently used): {exc}")
    expected = {
        "long_name": "frontier",
        "iso_name": "FRONTIER",
        "nickname": "ffr",
        "gltf_file": "custom_assets/jak3/levels/frontier/frontier.glb",
    }
    for key, value in expected.items():
        if data.get(key) != value:
            raise SystemExit(f"Unexpected {key} in frontier.jsonc: expected {value!r}, got {data.get(key)!r}")
    if len(data["long_name"]) > 10 or len(data["iso_name"]) > 8 or len(data["nickname"]) != 3:
        raise SystemExit("Level identifiers violate OpenGOAL naming limits")
    if data.get("double_sided_collide") is not False:
        raise SystemExit("The first Frontier prototype requires double_sided_collide=false")
    if not isinstance(data.get("actors"), list) or not isinstance(data.get("actor_groups"), list):
        raise SystemExit("frontier.jsonc must define actors and actor_groups as arrays")
    if data["actors"] or data["actor_groups"]:
        raise SystemExit("This staging helper is only approved for the current actor-free prototype")
    if data.get("region_trees") != {}:
        raise SystemExit("The first Frontier prototype must not register region trees yet")
    for key in ("textures", "custom_models", "art_groups"):
        if data.get(key, []) != []:
            raise SystemExit(
                f"The first Frontier prototype must keep {key} empty to avoid unverified asset dependencies"
            )
    dgo_text = dgo.read_text(encoding="utf-8")
    if '"FRONTIER.DGO"' not in dgo_text or '"frontier.go"' not in dgo_text:
        raise SystemExit("frontier.gd must package FRONTIER.DGO with frontier.go")
    if dgo_text.count('"frontier.go"') != 1:
        raise SystemExit("frontier.gd must include frontier.go exactly once")


def level_index_values(source: str) -> list[int]:
    """Return active level-load index values, normalizing decimal and GOAL hex literals."""
    searchable = mask_goal_strings(strip_goal_comments(source))
    values = []
    for match in re.finditer(r":index\s+(#x[0-9a-fA-F]+|[0-9]+)\b", searchable):
        token = match.group(1)
        values.append(int(token[2:], 16) if token.startswith("#x") else int(token, 10))
    return values


def frontier_definition_index(source: str) -> int:
    """Require one active Frontier definition with exactly one explicit index."""
    active = strip_goal_comments(source)
    definitions = list(re.finditer(r"\(define\s+frontier\b", active))
    if len(definitions) != 1:
        raise SystemExit(f"Expected exactly one active Frontier definition; found {len(definitions)}")
    start = definitions[0].start()
    remainder = active[definitions[0].end():]
    next_form = re.search(r"\n\(define\s+|\n\(#when\s+PC_PORT", remainder)
    end = definitions[0].end() + next_form.start() if next_form else len(active)
    block = mask_goal_strings(active[start:end])
    indices = re.findall(r":index\s+(#x[0-9a-fA-F]+|[0-9]+)\b", block)
    if len(indices) != 1:
        raise SystemExit(f"Frontier definition must contain exactly one :index; found {len(indices)}")
    token = indices[0]
    return int(token[2:], 16) if token.startswith("#x") else int(token, 10)


def preflight(project: Path) -> tuple[bool, bool]:
    """Check every source and destination before making any filesystem changes."""
    game_path = project / GAME_GP
    info_path = project / LEVEL_INFO
    if not game_path.is_file() or not info_path.is_file():
        raise SystemExit(f"Not a Jak 3 jak-project checkout: {project}")
    validate_project_assets()

    destination = project / "custom_assets/jak3/levels/frontier"
    if destination.exists():
        if not destination.is_dir():
            raise SystemExit(f"Asset destination exists but is not a directory: {destination}")
        for src in SOURCE_ASSETS.iterdir():
            dst = destination / src.name
            if not src.is_file() or not dst.is_file() or not filecmp.cmp(src, dst, shallow=False):
                raise SystemExit(f"Refusing to overwrite or mix different existing assets: {dst}")

    game_text = game_path.read_text(encoding="utf-8")
    active_game_text = strip_goal_comments(game_text)
    has_build = BUILD_LINE in active_game_text
    has_dgo = DGO_LINE in active_game_text
    if has_build != has_dgo:
        raise SystemExit("game.gp contains a partial Frontier registration; inspect it manually")
    if not has_build and active_game_text.count(GAME_ANCHOR) != 1:
        raise SystemExit("Could not find exactly one Jak 3 test-zone DGO anchor in game.gp")

    info_text = info_path.read_text(encoding="utf-8")
    active_info_text = strip_goal_comments(info_text)
    has_definition = "(define frontier" in active_info_text
    has_registration = "(cons! *level-load-list* 'frontier)" in active_info_text
    if has_definition != has_registration:
        raise SystemExit("level-info.gc contains a partial Frontier definition/registration; inspect it manually")
    indices = level_index_values(info_text)
    if has_definition:
        frontier_index = frontier_definition_index(info_text)
        if frontier_index != 0x129:
            raise SystemExit(f"Frontier must retain level index #x129; found {frontier_index:#x}")
        if indices.count(0x129) != 1:
            raise SystemExit("Frontier level index #x129 is duplicated by another level definition")
    else:
        if 0x129 in indices:
            raise SystemExit("Level index #x129 is already used in this checkout; choose a different free index before applying")
        if active_info_text.count(LEVEL_ANCHOR) != 1:
            raise SystemExit("Could not find exactly one test-zone PC_PORT registration in level-info.gc")
    return has_build, has_definition


def copy_assets(project: Path) -> None:
    destination = project / "custom_assets/jak3/levels/frontier"
    if destination.exists():
        print(f"Assets already staged and identical: {destination}")
        return
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(SOURCE_ASSETS, destination)
    print(f"Copied assets: {destination}")


def patch_game_gp(project: Path) -> None:
    path = project / GAME_GP
    text = path.read_text(encoding="utf-8")
    active_text = strip_goal_comments(text)
    if BUILD_LINE in active_text and DGO_LINE in active_text:
        print("game.gp already contains the complete Frontier registration")
        return
    backup(path)
    insertion = f"\n\n;; Forgotten Frontier custom level\n{BUILD_LINE}\n{DGO_LINE}"
    path.write_text(replace_active_anchor(text, GAME_ANCHOR, insertion), encoding="utf-8")
    print(f"Patched: {path}")


def patch_level_info(project: Path) -> None:
    path = project / LEVEL_INFO
    text = path.read_text(encoding="utf-8")
    if "(define frontier" in strip_goal_comments(text):
        print("level-info.gc already contains the complete Frontier definition and registration")
        return
    snippet = (ROOT / "patches/level-info-frontier.gc.txt").read_text(encoding="utf-8")
    backup(path)
    path.write_text(replace_active_anchor(text, LEVEL_ANCHOR, "\n\n" + snippet), encoding="utf-8")
    print(f"Patched: {path}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("jak_project", type=Path, help="Path to the OpenGOAL jak-project checkout")
    parser.add_argument("--check", action="store_true", help="Run all preflight checks without copying or editing files")
    args = parser.parse_args()
    project = args.jak_project.expanduser().resolve()

    # Preflight is deliberately completed before the first copy, backup, or edit.
    has_build, has_definition = preflight(project)
    if args.check:
        print("Preflight passed. No files were changed.")
        return

    copy_assets(project)
    if not has_build:
        patch_game_gp(project)
    else:
        print("game.gp registration already present")
    if not has_definition:
        patch_level_info(project)
    else:
        print("level-info.gc registration already present")

    print("\nForgotten Frontier source integration staged.")
    print("Next: launch goalc for Jak 3 and run (mi). Then start gk in debug mode and choose Game > Continue > frontier-start.")
    print("This script does not compile or launch the game.")


if __name__ == "__main__":
    main()
