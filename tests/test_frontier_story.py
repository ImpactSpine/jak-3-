#!/usr/bin/env python3
"""Tests for the data-only Forgotten Frontier story beat sheet."""
from __future__ import annotations

import importlib.util
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "validate_frontier_story", ROOT / "tools/validate_frontier_story.py"
)
validator = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(validator)


class FrontierStoryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.story = json.loads(
            (ROOT / "story/forgotten_frontier/prologue.json").read_text(encoding="utf-8")
        )

    def test_story_sheet_is_valid(self):
        self.assertEqual(validator.validate_story(self.story), [])

    def test_duplicate_beat_ids_are_rejected(self):
        broken = json.loads(json.dumps(self.story))
        broken["beats"][1]["id"] = broken["beats"][0]["id"]
        self.assertTrue(any("duplicate beat id" in e for e in validator.validate_story(broken)))

    def test_runtime_cannot_be_claimed_before_integration(self):
        broken = json.loads(json.dumps(self.story))
        broken["runtime_implemented"] = True
        self.assertTrue(any("runtime_implemented" in e for e in validator.validate_story(broken)))

    def test_out_of_order_beats_are_rejected(self):\n        broken = json.loads(json.dumps(self.story))\n        broken["beats"][1]["order"] = 5\n        self.assertTrue(any("ascending order" in e for e in validator.validate_story(broken)))\n\n    def test_continue_point_matches_level_registration(self):
        broken = json.loads(json.dumps(self.story))
        broken["entry_continue"] = "start"
        self.assertTrue(any("entry_continue" in e for e in validator.validate_story(broken)))


if __name__ == "__main__":
    unittest.main()
