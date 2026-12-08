import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import bootstrap_frontier_mod_base as bootstrap


class BootstrapModBaseTests(unittest.TestCase):
    def test_base_revision_is_pinned(self):
        self.assertEqual(len(bootstrap.BASE_COMMIT), 40)
        self.assertEqual(bootstrap.BASE_BRANCH, "master-dev")
        self.assertIn("jak-project.git", bootstrap.BASE_URL)

    def test_existing_destination_is_never_overwritten(self):
        with tempfile.TemporaryDirectory() as temp:
            existing = Path(temp) / "existing"
            existing.mkdir()
            with self.assertRaises(SystemExit):
                bootstrap.validate_destination(existing)

    def test_new_destination_parent_must_exist(self):
        with tempfile.TemporaryDirectory() as temp:
            missing_parent = Path(temp) / "missing" / "checkout"
            with self.assertRaises(SystemExit):
                bootstrap.validate_destination(missing_parent)


if __name__ == "__main__":
    unittest.main()
