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
                sample_count = 41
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
                    underside + 1e-6, max(heights) + 0.05,
                    f"{name} slab lacks the 0.05-unit terrain clearance",
                )

    def test_platform_height_rejects_invalid_sampling_and_clearance(self):
        spec = generator.PLATFORM_SPECS[0]
        with self.assertRaises(ValueError):
            generator.platform_top_height(*spec[1:6], samples=1)
        with self.assertRaises(ValueError):
            generator.platform_top_height(*spec[1:6], clearance=-0.01)

    def test_generated_glb_has_expected_binary_header(self):
        data = generator.build_glb()
        self.assertEqual(data[:4], b"glTF")
        self.assertEqual(int.from_bytes(data[4:8], "little"), 2)
        self.assertEqual(int.from_bytes(data[8:12], "little"), len(data))


if __name__ == "__main__":
    unittest.main()
