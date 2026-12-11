#!/usr/bin/env python3
"""Generate the original, texture-free Forgotten Frontier terrain and traversal blockout GLB."""
from __future__ import annotations

import argparse
import json
import math
import struct
from pathlib import Path


def terrain_height(x: float, z: float) -> float:
    shelf = 7.5 / (1.0 + math.exp(-(x - 28.0) / 5.5))
    ridge = 3.0 * math.exp(-((z + 38.0) / 17.0) ** 2) * math.exp(-((x + 28.0) / 42.0) ** 2)
    western_mound = 2.2 * math.exp(-(((x + 48.0) / 18.0) ** 2 + ((z - 18.0) / 25.0) ** 2))
    basin = -1.4 * math.exp(-(((x - 2.0) / 34.0) ** 2 + ((z + 5.0) / 30.0) ** 2))
    undulation = 0.55 * math.sin(x / 13.0) * math.cos(z / 17.0) + 0.25 * math.sin((x + z) / 8.0)
    pass_cut = 3.6 * math.exp(-((z - 8.0) / 13.0) ** 2) * math.exp(-((x - 29.0) / 13.0) ** 2)
    return shelf + ridge + western_mound + basin + undulation - pass_cut

# name, x, z, width, depth, rise above highest terrain, slab thickness
PLATFORM_SPECS = (
    ("west-rise-step-a", -48.0, 18.0, 12.0, 10.0, 1.0, 1.0),
    ("west-rise-step-b", -35.0, 0.0, 11.0, 9.0, 1.0, 1.0),
    ("north-ridge-ledge", -20.0, -42.0, 14.0, 10.0, 1.0, 1.0),
    ("saddle-step", 22.0, 8.0, 10.0, 8.0, 1.0, 1.0),
    ("shelf-landing", 60.0, -2.0, 12.0, 10.0, 1.0, 1.0),
    ("eastern-overlook", 65.0, -16.0, 12.0, 10.0, 1.2, 1.2),
)


def platform_top_height(x: float, z: float, width: float, depth: float,
                        rise: float, samples: int = 5) -> float:
    """Return a slab top above the highest sampled terrain point in its footprint."""
    if samples < 2:
        raise ValueError("platform terrain sampling requires at least two samples per axis")
    terrain_max = max(
        terrain_height(x - width / 2.0 + width * ix / (samples - 1),
                       z - depth / 2.0 + depth * iz / (samples - 1))
        for ix in range(samples)
        for iz in range(samples)
    )
    return terrain_max + rise


def add_box(vertices, indices, colors, cx, cz, width, depth, top, height, color):
    """Add a low-poly six-sided collision platform with flat-shaded face vertices."""
    x0, x1 = cx - width / 2.0, cx + width / 2.0
    z0, z1 = cz - depth / 2.0, cz + depth / 2.0
    y0, y1 = top - height, top
    corners = [
        (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
        (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1),
    ]
    # Each face is wound outwards; vertices are duplicated for flat normals.
    faces = [
        (0, 3, 2, 1), (4, 5, 6, 7), (0, 4, 7, 3),
        (1, 2, 6, 5), (0, 1, 5, 4), (3, 7, 6, 2),
    ]
    for face in faces:
        base = len(vertices)
        vertices.extend(corners[i] for i in face)
        colors.extend([color + (1.0,)] * 4)
        indices.extend((base, base + 1, base + 2, base, base + 2, base + 3))


def build_glb() -> bytes:
    grid = 13
    coords = [-80.0 + i * (160.0 / (grid - 1)) for i in range(grid)]
    vertices = []
    colors = []
    for z in coords:
        for x in coords:
            y = terrain_height(x, z)
            vertices.append((x, y, z))
            if y > 6.0:
                base = (0.56, 0.52, 0.43)
            elif y > 3.0:
                base = (0.48, 0.46, 0.36)
            elif y < 0.0:
                base = (0.31, 0.38, 0.30)
            else:
                base = (0.39, 0.43, 0.32)
            variation = 0.025 * math.sin(x * 0.17 + z * 0.11)
            colors.append(tuple(max(0.0, min(1.0, value + variation)) for value in base) + (1.0,))

    indices = []
    for row in range(grid - 1):
        for col in range(grid - 1):
            a = row * grid + col
            b, c, d = a + 1, a + grid, a + grid + 1
            indices.extend((a, c, b, b, c, d))

    # Broad, low-profile stepping platforms with clear undersides.
    stone = (0.57, 0.49, 0.36)
    for _name, x, z, width, depth, rise, thickness in PLATFORM_SPECS:
        top = platform_top_height(x, z, width, depth, rise, samples=9)
        add_box(vertices, indices, colors, x, z, width, depth, top, thickness, stone)

    # First architectural landmark: four substantial rectangular pillars.
    # No cylinders, bevels, intersecting lintels or decorative inner faces.
    pillars = (
        ("ruin-pillar-nw", -48.0, -28.0, 5.0, 5.0, 8.0),
        ("ruin-pillar-ne", -27.0, -28.0, 5.0, 5.0, 8.0),
        ("ruin-pillar-sw", -48.0, -7.0, 5.0, 5.0, 8.0),
        ("ruin-pillar-se", -27.0, -7.0, 5.0, 5.0, 8.0),
    )
    pillar_color = (0.48, 0.43, 0.34)
    for _name, x, z, width, depth, height in pillars:
        base = platform_top_height(x, z, width, depth, 0.35, samples=9)
        add_box(vertices, indices, colors, x, z, width, depth,
                base + height, height, pillar_color)

    # Two low ruin walls create a readable silhouette without intersecting pillars.
    walls = (
        ("ruin-west-wall", -63.0, -17.5, 2.5, 16.0, 4.0),
        ("ruin-south-wall", -37.5, 3.0, 16.0, 2.5, 4.0),
    )
    wall_color = (0.52, 0.46, 0.36)
    for _name, x, z, width, depth, height in walls:
        base = platform_top_height(x, z, width, depth, 0.35, samples=9)
        add_box(vertices, indices, colors, x, z, width, depth,
                base + height, height, wall_color)

    normals = [[0.0, 0.0, 0.0] for _ in vertices]
    for offset in range(0, len(indices), 3):
        ia, ib, ic = indices[offset:offset + 3]
        a, b, c = vertices[ia], vertices[ib], vertices[ic]
        u = tuple(b[i] - a[i] for i in range(3))
        v = tuple(c[i] - a[i] for i in range(3))
        normal = (u[1] * v[2] - u[2] * v[1],
                  u[2] * v[0] - u[0] * v[2],
                  u[0] * v[1] - u[1] * v[0])
        for vertex_index in (ia, ib, ic):
            for axis in range(3):
                normals[vertex_index][axis] += normal[axis]
    for normal in normals:
        length = math.sqrt(sum(component * component for component in normal)) or 1.0
        normal[:] = [component / length for component in normal]

    binary = bytearray()
    views = []

    def add_buffer(data: bytes, target: int) -> int:
        while len(binary) % 4:
            binary.append(0)
        offset = len(binary)
        binary.extend(data)
        views.append({"buffer": 0, "byteOffset": offset, "byteLength": len(data), "target": target})
        return len(views) - 1

    position_view = add_buffer(b"".join(struct.pack("<3f", *v) for v in vertices), 34962)
    normal_view = add_buffer(b"".join(struct.pack("<3f", *v) for v in normals), 34962)
    color_view = add_buffer(b"".join(struct.pack("<4f", *v) for v in colors), 34962)
    index_view = add_buffer(struct.pack(f"<{len(indices)}H", *indices), 34963)
    while len(binary) % 4:
        binary.append(0)

    gltf = {
        "asset": {"version": "2.0", "generator": "Forgotten Frontier original traversal blockout generator"},
        "scene": 0,
        "scenes": [{"nodes": [0]}],
        "nodes": [{"mesh": 0, "name": "Frontier_terrain_and_traversal_collision"}],
        "meshes": [{"name": "Frontier_terrain_and_platforms", "primitives": [{
            "attributes": {"POSITION": 0, "NORMAL": 1, "COLOR_0": 2},
            "indices": 3, "mode": 4
        }]}],
        "buffers": [{"byteLength": len(binary)}],
        "bufferViews": views,
        "accessors": [
            {"bufferView": position_view, "componentType": 5126, "count": len(vertices), "type": "VEC3",
             "min": [-80.0, min(v[1] for v in vertices), -80.0],
             "max": [80.0, max(v[1] for v in vertices), 80.0]},
            {"bufferView": normal_view, "componentType": 5126, "count": len(vertices), "type": "VEC3"},
            {"bufferView": color_view, "componentType": 5126, "count": len(vertices), "type": "VEC4"},
            {"bufferView": index_view, "componentType": 5123, "count": len(indices), "type": "SCALAR",
             "min": [0], "max": [max(indices)]},
        ],
    }
    json_chunk = json.dumps(gltf, separators=(",", ":")).encode("utf-8")
    json_chunk += b" " * ((4 - len(json_chunk) % 4) % 4)
    json_block = struct.pack("<I4s", len(json_chunk), b"JSON") + json_chunk
    bin_block = struct.pack("<I4s", len(binary), b"BIN\0") + binary
    total_length = 12 + len(json_block) + len(bin_block)
    return struct.pack("<4sII", b"glTF", 2, total_length) + json_block + bin_block


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path,
                        default=Path("custom_assets/jak3/levels/frontier/frontier.glb"))
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    data = build_glb()
    args.output.write_bytes(data)
    print(f"Wrote {args.output} ({len(data)} bytes)")
    print("Includes 13x13 continuous terrain, six traversal platforms, four rectangular pillars and two ruin walls.")
    print("Architectural collision uses closed rectangular prisms; no curved or intentionally intersecting meshes.")
    print("Run validate_level_assets.py next; OpenGOAL compilation and in-game collision still require a local test.")


if __name__ == "__main__":
    main()
