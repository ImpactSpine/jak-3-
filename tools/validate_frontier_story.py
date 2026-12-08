#!/usr/bin/env python3
"""Validate the data-only Forgotten Frontier opening-story beat sheet."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STORY_PATH = ROOT / "story/forgotten_frontier/prologue.json"
ALLOWED_KINDS = {
    "environmental",
    "dialogue",
    "radio_dialogue",
    "mission_transition",
}


def validate_story(data: dict) -> list[str]:
    errors: list[str] = []
    if data.get("schema_version") != 1:
        errors.append("schema_version must be 1")
    if data.get("story_id") != "forgotten_frontier_prologue":
        errors.append("unexpected story_id")
    if data.get("entry_level") != "frontier":
        errors.append("entry_level must be frontier")
    if data.get("entry_continue") != "frontier-start":
        errors.append("entry_continue must match the registered continue point")
    if data.get("runtime_implemented") is not False:
        errors.append("runtime_implemented must remain false until runtime integration exists")

    beats = data.get("beats")
    if not isinstance(beats, list) or not beats:
        return errors + ["beats must be a non-empty list"]

    ids: set[str] = set()
    orders: set[int] = set()
    for index, beat in enumerate(beats):
        prefix = f"beats[{index}]"
        if not isinstance(beat, dict):
            errors.append(f"{prefix} must be an object")
            continue
        beat_id = beat.get("id")
        if not isinstance(beat_id, str) or not beat_id.strip():
            errors.append(f"{prefix}.id must be a non-empty string")
        elif beat_id in ids:
            errors.append(f"duplicate beat id: {beat_id}")
        else:
            ids.add(beat_id)

        order = beat.get("order")
        if not isinstance(order, int) or order <= 0:
            errors.append(f"{prefix}.order must be a positive integer")
        elif order in orders:
            errors.append(f"duplicate beat order: {order}")
        else:
            orders.add(order)

        if beat.get("kind") not in ALLOWED_KINDS:
            errors.append(f"{prefix}.kind is not supported")
        for field in ("trigger", "location", "speaker", "text", "objective"):
            if not isinstance(beat.get(field), str):
                errors.append(f"{prefix}.{field} must be a string")
        if beat.get("runtime_status") != "design_only":
            errors.append(f"{prefix}.runtime_status must be design_only")

    ordered_values = [beat.get("order") for beat in beats if isinstance(beat, dict) and isinstance(beat.get("order"), int)]\n    if ordered_values != sorted(ordered_values):
        errors.append("beats must be ordered by ascending order")
    return errors


def main() -> int:
    data = json.loads(STORY_PATH.read_text(encoding="utf-8"))
    errors = validate_story(data)
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1
    print(f"Validated {len(data['beats'])} narrative beats: {STORY_PATH.relative_to(ROOT)}")
    print("Note: narrative data is not connected to the OpenGOAL runtime yet.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
