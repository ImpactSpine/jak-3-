#!/usr/bin/env python3
"""Regression tests for the deterministic Forgotten Frontier blockout generator."""
from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "generate_frontier_blockout", ROOT / "tools/generate_frontier_blockout.py"
)
generator = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(generator)


class FrontierGeneratorTests(unittest.TestCase):
    def test_glb_generation_is_deterministic(self):
        self.assertEqual(generator.build_glb(), generator.build_glb())

    def test_platform_undersides_clear_sampled_terrain(self):
        for name, x, z, width, depth, rise, thickness in generator.PLATFORM_SPECS:
            with self.subTest(platform=name):
                sample_count = 5
                heights = [
                    generator.terrain_height(
                        x - width / 2.0 + width * ix / (sample_count - 1),
                        z - depth / 2.0 + depth * iz / (sample_count - 1),
                    )
                    for ix in range(sample_count)
                    for iz in range(sample_count)
                ]
                top = generator.platform_top_height(x, z, width, depth, rise)
                underside = top - thickness
                self.assertGreaterEqual(
                    underside + 1e-6, max(heights),
                    f"{name} slab intersects the sampled terrain",
                )

    def test_v2_has_dense_terrain_and_rectangular_ruin_geometry(self):
        data = generator.build_glb()
        json_length = int.from_bytes(data[12:16], "little")
        gltf = __import__("json").loads(data[20:20 + json_length].decode("utf-8").rstrip(" \\t\\r\\n\\0"))
        position = gltf["accessors"][0]
        indices = gltf["accessors"][3]
        # 13x13 terrain + six slabs + four pillars + one wall.
        self.assertEqual(position["count"], 433)
        self.assertEqual(indices["count"], 1260)

    def test_generated_glb_has_expected_binary_header(self):
        data = generator.build_glb()
        self.assertEqual(data[:4], b"glTF")
        self.assertEqual(int.from_bytes(data[4:8], "little"), 2)
        self.assertEqual(int.from_bytes(data[8:12], "little"), len(data))


if __name__ == "__main__":
    unittest.main()
