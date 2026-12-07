#!/usr/bin/env python3
"""Structural checks for the original Forgotten Frontier level assets.

This does not replace the OpenGOAL level builder or an in-game test.
"""
from __future__ import annotations

import json
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LEVEL = ROOT / "custom_assets/jak3/levels/frontier"
JSONC = LEVEL / "frontier.jsonc"
GLB = LEVEL / "frontier.glb"


def fail(message: str) -> None:
    raise SystemExit(f"ERROR: {message}")


def main() -> None:
    try:
        level = json.loads(JSONC.read_text(encoding="utf-8"))
    except Exception as exc:
        fail(f"frontier.jsonc is not valid JSON/JSONC without comments: {exc}")

    for key in ("long_name", "iso_name", "nickname", "gltf_file",
                "double_sided_collide", "region_trees", "actors"):
        if key not in level:
            fail(f"missing required level field: {key}")

    if len(level["long_name"]) > 10:
        fail("long_name exceeds the 10-character limit")
    if len(level["iso_name"]) > 8 or level["iso_name"] != level["iso_name"].upper():
        fail("iso_name must be uppercase and at most 8 characters")
    if len(level["nickname"]) != 3 or level["nickname"] != level["nickname"].lower():
        fail("nickname must be exactly 3 lowercase characters")

    glb_path = ROOT / level["gltf_file"]
    if not glb_path.is_file():
        fail(f"GLB referenced by JSONC does not exist: {glb_path}")

    data = glb_path.read_bytes()
    if len(data) < 20:
        fail("GLB is too short")
    magic, version, declared_length = struct.unpack_from("<4sII", data, 0)
    if magic != b"glTF" or version != 2:
        fail("file is not a glTF 2.0 binary container")
    if declared_length != len(data):
        fail(f"GLB length mismatch: header={declared_length}, actual={len(data)}")

    json_length, json_type = struct.unpack_from("<I4s", data, 12)
    if json_type != b"JSON":
        fail("first GLB chunk must be JSON")
    json_start = 20
    json_end = json_start + json_length
    if json_end + 8 > len(data):
        fail("JSON chunk extends beyond GLB bounds")
    try:
        gltf = json.loads(data[json_start:json_end].decode("utf-8").rstrip(" \t\r\n\0"))
    except Exception as exc:
        fail(f"GLB JSON chunk is invalid: {exc}")

    bin_length, bin_type = struct.unpack_from("<I4s", data, json_end)
    if bin_type != b"BIN\0":
        fail("second GLB chunk must be BIN")
    if json_end + 8 + bin_length != len(data):
        fail("BIN chunk length does not match the end of the GLB")
    if not gltf.get("meshes") or not gltf.get("accessors"):
        fail("GLB must contain at least one mesh and accessor")
    attributes = gltf["meshes"][0]["primitives"][0].get("attributes", {})
    if "POSITION" not in attributes or "COLOR_0" not in attributes:
        fail("mesh must contain POSITION and COLOR_0 attributes")
    if "NORMAL" not in attributes:
        fail("mesh must contain NORMAL attributes")

    print("Forgotten Frontier asset structure: PASS")
    print(f"  GLB: {len(data)} bytes; {len(gltf['meshes'])} mesh(es)")
    print("  Note: OpenGOAL compilation and in-game loading are not tested here.")


if __name__ == "__main__":
    main()
