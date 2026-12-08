import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import validate_launcher_catalog as validator


class LauncherCatalogTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = json.loads((ROOT / "mod-source/index.json").read_text(encoding="utf-8"))

    def test_draft_metadata_is_valid(self):
        self.assertEqual(validator.validate(self.catalog), [])

    def test_release_requires_a_real_archive(self):
        self.assertTrue(any("no installable release" in error for error in validator.validate(self.catalog, True)))

    def test_external_link_is_forbidden(self):
        broken = json.loads(json.dumps(self.catalog))
        broken["mods"]["forgotten-frontier"]["externalLink"] = "https://github.com/ImpactSpine/jak-3-"
        self.assertTrue(any("externalLink" in error for error in validator.validate(broken)))

    def test_release_must_target_jak3_and_have_windows_archive(self):
        release = json.loads(json.dumps(self.catalog))
        release["mods"]["forgotten-frontier"]["versions"] = [{
            "version": "0.1.0",
            "publishedDate": "2026-12-08T12:00:00Z",
            "supportedGames": ["jak3"],
            "assets": {"windows": "https://example.com/windows.zip"}
        }]
        self.assertEqual(validator.validate(release, True), [])
        release["mods"]["forgotten-frontier"]["versions"][0]["assets"]["windows"] = None
        self.assertTrue(any("assets.windows" in error for error in validator.validate(release, True)))


if __name__ == "__main__":
    unittest.main()
