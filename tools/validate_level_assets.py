#!/usr/bin/env python3
"""Structural checks for Forgotten Frontier assets; not an OpenGOAL build test."""
from __future__ import annotations

import json
import math
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LEVEL = ROOT / "custom_assets/jak3/levels/frontier"
JSONC = LEVEL / "frontier.jsonc"
COMPONENT_SIZES = {5121: 1, 5123: 2, 5125: 4, 5126: 4}
TYPE_COMPONENTS = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4,
                   "MAT2": 4, "MAT3": 9, "MAT4": 16}
COMPONENT_FORMATS = {5121: "B", 5123: "H", 5125: "I", 5126: "f"}


def fail(message: str) -> None:
    raise SystemExit(f"ERROR: {message}")


def main() -> None:
    try:
        level = json.loads(JSONC.read_text(encoding="utf-8"))
    except Exception as exc:
        fail(f"frontier.jsonc is not valid JSON/JSONC without comments: {exc}")

    required = ("long_name", "iso_name", "nickname", "gltf_file",
                "double_sided_collide", "region_trees", "actors")
    for key in required:
        if key not in level:
            fail(f"missing required level field: {key}")

    if not isinstance(level["long_name"], str) or not 1 <= len(level["long_name"]) <= 10:
        fail("long_name must be a non-empty string of at most 10 characters")
    if not isinstance(level["iso_name"], str) or not 1 <= len(level["iso_name"]) <= 8 or level["iso_name"] != level["iso_name"].upper():
        fail("iso_name must be uppercase and at most 8 characters")
    if not isinstance(level["nickname"], str) or len(level["nickname"]) != 3 or level["nickname"] != level["nickname"].lower():
        fail("nickname must be exactly 3 lowercase characters")
    if not isinstance(level["region_trees"], dict):
        fail("region_trees must be a JSON object")
    if not isinstance(level["actors"], list):
        fail("actors must be a JSON array")
    if not isinstance(level["gltf_file"], str):
        fail("gltf_file must be a repository-relative path")
    expected = {"long_name": "frontier", "iso_name": "FRONTIER", "nickname": "ffr"}
    for key, value in expected.items():
        if level[key] != value:
            fail(f"{key} must remain {value!r} for the current prototype")
    if level["double_sided_collide"] is not False:
        fail("the geometry-only prototype requires double_sided_collide=false")
    if level["actors"] or level.get("actor_groups", []) or level["region_trees"]:
        fail("actors, actor_groups and region_trees must remain empty until runtime integration is verified")
    for key in ("textures", "custom_models", "art_groups"):
        if level.get(key, []) != []:
            fail(f"{key} must remain empty until the corresponding asset pipeline is verified")
    if level.get("automatic_wall_detection") is not True:
        fail("automatic_wall_detection must remain enabled for the current collision blockout")
    if not isinstance(level.get("automatic_wall_angle"), (int, float)) or not 0.0 < level["automatic_wall_angle"] < 90.0:
        fail("automatic_wall_angle must be between 0 and 90 degrees")

    glb_path = (ROOT / level["gltf_file"]).resolve()
    if ROOT.resolve() not in glb_path.parents:
        fail("gltf_file must resolve inside the repository")
    if not glb_path.is_file():
        fail(f"GLB referenced by JSONC does not exist: {glb_path}")

    data = glb_path.read_bytes()
    if len(data) < 28:
        fail("GLB is too short")
    magic, version, declared_length = struct.unpack_from("<4sII", data, 0)
    if magic != b"glTF" or version != 2:
        fail("file is not a glTF 2.0 binary container")
    if declared_length != len(data):
        fail(f"GLB length mismatch: header={declared_length}, actual={len(data)}")

    json_length, json_type = struct.unpack_from("<I4s", data, 12)
    if json_type != b"JSON" or json_length % 4:
        fail("first GLB chunk must be a 4-byte-aligned JSON chunk")
    json_start = 20
    json_end = json_start + json_length
    if json_end + 8 > len(data):
        fail("JSON chunk extends beyond GLB bounds")
    try:
        gltf = json.loads(data[json_start:json_end].decode("utf-8").rstrip(" \t\r\n\0"))
    except Exception as exc:
        fail(f"GLB JSON chunk is invalid: {exc}")

    bin_length, bin_type = struct.unpack_from("<I4s", data, json_end)
    bin_start = json_end + 8
    if bin_type != b"BIN\0" or bin_length % 4:
        fail("second GLB chunk must be a 4-byte-aligned BIN chunk")
    if bin_start + bin_length != len(data):
        fail("BIN chunk length does not match the end of the GLB")
    binary = data[bin_start:bin_start + bin_length]

    if not gltf.get("meshes") or not gltf.get("accessors") or not gltf.get("bufferViews"):
        fail("GLB must contain meshes, accessors and bufferViews")
    if len(gltf.get("buffers", [])) != 1 or gltf["buffers"][0].get("byteLength") != len(binary):
        fail("GLB must declare exactly one buffer matching the BIN chunk length")

    for i, view in enumerate(gltf["bufferViews"]):
        offset = view.get("byteOffset", 0)
        length = view.get("byteLength", -1)
        if view.get("buffer") != 0 or not isinstance(offset, int) or not isinstance(length, int):
            fail(f"bufferView {i} has invalid buffer, offset or length")
        if offset < 0 or length < 0 or offset + length > len(binary):
            fail(f"bufferView {i} is outside the BIN chunk")
        if offset % 4:
            fail(f"bufferView {i} byteOffset must be 4-byte aligned")

    for i, accessor in enumerate(gltf["accessors"]):
        view_index = accessor.get("bufferView")
        if view_index is None or not isinstance(view_index, int) or not 0 <= view_index < len(gltf["bufferViews"]):
            fail(f"accessor {i} has no valid bufferView")
        count = accessor.get("count", 0)
        component_type = accessor.get("componentType")
        component_count = TYPE_COMPONENTS.get(accessor.get("type"))
        component_size = COMPONENT_SIZES.get(component_type)
        if not isinstance(count, int) or count <= 0 or component_size is None or component_count is None:
            fail(f"accessor {i} has invalid count, componentType or type")
        view = gltf["bufferViews"][view_index]
        element_size = component_size * component_count
        stride = view.get("byteStride", element_size)
        accessor_offset = accessor.get("byteOffset", 0)
        if not isinstance(stride, int) or stride < element_size or stride % component_size:
            fail(f"accessor {i} has invalid byteStride")
        if not isinstance(accessor_offset, int) or accessor_offset < 0:
            fail(f"accessor {i} has invalid byteOffset")
        if (view["byteOffset"] + accessor_offset) % component_size:
            fail(f"accessor {i} is not aligned to its component size")
        if "byteStride" in view and (stride > 252 or stride % 4):
            fail(f"accessor {i} uses an invalid glTF byteStride")
        required_bytes = accessor_offset + (count - 1) * stride + element_size
        if required_bytes > view["byteLength"]:
            fail(f"accessor {i} reads beyond its bufferView")

    triangle_count = 0
    primitive_count = 0
    for mesh in gltf["meshes"]:
        for primitive in mesh.get("primitives", []):
            primitive_count += 1
            if primitive.get("mode", 4) != 4:
                fail("all level primitives must use TRIANGLES mode")
            attributes = primitive.get("attributes", {})
            for semantic in ("POSITION", "NORMAL", "COLOR_0"):
                if semantic not in attributes:
                    fail(f"mesh primitive is missing {semantic}")
                accessor_index = attributes[semantic]
                if not isinstance(accessor_index, int) or not 0 <= accessor_index < len(gltf["accessors"]):
                    fail(f"mesh primitive has invalid {semantic} accessor")
            indices_index = primitive.get("indices")
            if not isinstance(indices_index, int) or not 0 <= indices_index < len(gltf["accessors"]):
                fail("mesh primitive must have a valid index accessor")
            indices = gltf["accessors"][indices_index]
            if indices.get("type") != "SCALAR" or indices.get("componentType") not in (5121, 5123, 5125):
                fail("triangle indices must use an unsigned scalar accessor")
            if indices.get("count", 0) % 3:
                fail("triangle index count must be divisible by 3")
            vertex_count = gltf["accessors"][attributes["POSITION"]].get("count", 0)
            for semantic in ("NORMAL", "COLOR_0"):
                if gltf["accessors"][attributes[semantic]].get("count") != vertex_count:
                    fail(f"{semantic} accessor count must match POSITION")
            # Read the actual binary index stream instead of trusting accessor min/max metadata.
            index_view = gltf["bufferViews"][indices["bufferView"]]
            index_size = COMPONENT_SIZES[indices["componentType"]]
            index_stride = index_view.get("byteStride", index_size)
            index_start = index_view.get("byteOffset", 0) + indices.get("byteOffset", 0)
            index_format = "<" + COMPONENT_FORMATS[indices["componentType"]]
            max_index = -1
            for item in range(indices["count"]):
                value = struct.unpack_from(index_format, binary, index_start + item * index_stride)[0]
                if value >= vertex_count:
                    fail(f"mesh index {item} references vertex {value}, outside POSITION")
                max_index = max(max_index, value)
            if indices.get("max", [max_index])[0] != max_index:
                fail("index accessor max metadata does not match its binary data")

            # Jak's level geometry depends on usable finite positions, normals and colors.
            for semantic, expected_type in (("POSITION", "VEC3"), ("NORMAL", "VEC3")):
                accessor = gltf["accessors"][attributes[semantic]]
                if accessor.get("componentType") != 5126 or accessor.get("type") != expected_type:
                    fail(f"{semantic} must use a float {expected_type} accessor")
                view = gltf["bufferViews"][accessor["bufferView"]]
                stride = view.get("byteStride", 12)
                start = view.get("byteOffset", 0) + accessor.get("byteOffset", 0)
                vectors = []
                for item in range(vertex_count):
                    values = struct.unpack_from("<3f", binary, start + item * stride)
                    if not all(math.isfinite(value) for value in values):
                        fail(f"{semantic} contains a non-finite value at vertex {item}")
                    vectors.append(values)
                if semantic == "POSITION":
                    positions = vectors
                else:
                    normals = vectors

                if semantic == "NORMAL":
                    for item, normal in enumerate(normals):
                        length = math.sqrt(sum(component * component for component in normal))
                        if not 0.98 <= length <= 1.02:
                            fail(f"NORMAL is not unit length at vertex {item} (length={length:.5f})")
            color_accessor = gltf["accessors"][attributes["COLOR_0"]]
            if color_accessor.get("componentType") != 5126 or color_accessor.get("type") != "VEC4":
                fail("COLOR_0 must use a float VEC4 accessor")
            color_view = gltf["bufferViews"][color_accessor["bufferView"]]
            color_stride = color_view.get("byteStride", 16)
            color_start = color_view.get("byteOffset", 0) + color_accessor.get("byteOffset", 0)
            for item in range(vertex_count):
                rgba = struct.unpack_from("<4f", binary, color_start + item * color_stride)
                if not all(math.isfinite(value) and 0.0 <= value <= 1.0 for value in rgba):
                    fail(f"COLOR_0 contains an invalid color at vertex {item}")
            triangle_count += indices["count"] // 3

            # Validate actual triangle geometry against the supplied vertex normals.
            seen_triangles = set()
            min_area = float("inf")
            for item in range(0, indices["count"], 3):
                tri = tuple(struct.unpack_from(index_format, binary, index_start + offset * index_stride)[0]
                            for offset in (item, item + 1, item + 2))
                if len(set(tri)) != 3:
                    fail(f"triangle {item // 3} repeats a vertex index")
                canonical = tuple(sorted(tri))
                if canonical in seen_triangles:
                    fail(f"triangle {item // 3} duplicates an earlier triangle")
                seen_triangles.add(canonical)

                a, b, c = (positions[index] for index in tri)
                ab = tuple(b[axis] - a[axis] for axis in range(3))
                ac = tuple(c[axis] - a[axis] for axis in range(3))
                face = (ab[1] * ac[2] - ab[2] * ac[1],
                        ab[2] * ac[0] - ab[0] * ac[2],
                        ab[0] * ac[1] - ab[1] * ac[0])
                face_length = math.sqrt(sum(component * component for component in face))
                area = face_length * 0.5
                min_area = min(min_area, area)
                if not math.isfinite(area) or area < 1e-6:
                    fail(f"triangle {item // 3} is degenerate (area={area:.8g})")
                for vertex_index in tri:
                    dot = sum(face[axis] * normals[vertex_index][axis] for axis in range(3)) / face_length
                    if dot < 0.10:
                        fail(f"triangle {item // 3} has inconsistent winding/normals at vertex {vertex_index} (dot={dot:.4f})")
            print(f"  Mesh quality: min triangle area {min_area:.5f}; no degenerate/duplicate faces; normals aligned")

    if primitive_count == 0 or triangle_count == 0:
        fail("GLB must contain at least one indexed triangle primitive")

    print("Forgotten Frontier asset structure: PASS")
    vertex_count = gltf["accessors"][0]["count"]
    print(f"  GLB: {len(data)} bytes; {vertex_count} vertices; {primitive_count} primitive(s); {triangle_count} triangle(s)")
    print("  Buffer and accessor bounds: PASS")
    print("  Binary indices and finite vertex attributes: PASS")
    print("  Collision note: OpenGOAL extracts collision triangles from mesh primitives by default.")
    print("  OpenGOAL compilation and in-game loading are not tested here.")


if __name__ == "__main__":
    main()
