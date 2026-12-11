#!/usr/bin/env python3
"""Regression tests for the safe Forgotten Frontier staging helper."""
from __future__ import annotations

import contextlib
import importlib.util
import io
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("prepare_frontier", ROOT / "tools/prepare_frontier.py")
prepare = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(prepare)


class PrepareFrontierTests(unittest.TestCase):
    def test_goal_comment_stripping_preserves_quoted_semicolons(self):
        source = '(define note "keep;this") ; remove this comment\n'
        self.assertEqual(
            prepare.strip_goal_comments(source),
            '(define note "keep;this") \n',
        )

    def test_goal_comment_stripping_handles_escaped_quotes(self):
        source = '(define note "escaped \\" ; still string") ; remove this\n'
        self.assertEqual(
            prepare.strip_goal_comments(source),
            '(define note "escaped \\" ; still string") \n',
        )

    def make_project(self, root: Path) -> Path:
        project = root / "jak-project"
        (project / prepare.GAME_GP).parent.mkdir(parents=True)
        (project / prepare.LEVEL_INFO).parent.mkdir(parents=True)
        (project / prepare.GAME_GP).write_text(
            ";; custom levels\n" + prepare.GAME_ANCHOR + "\n", encoding="utf-8"
        )
        (project / prepare.LEVEL_INFO).write_text(
            ";; level list\n" + prepare.LEVEL_ANCHOR + "\n", encoding="utf-8"
        )
        return project

    def test_comment_only_registrations_and_anchors_are_ignored(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = self.make_project(Path(tmp))
            game = project / prepare.GAME_GP
            info = project / prepare.LEVEL_INFO
            game.write_text(
                game.read_text(encoding="utf-8")
                + "\n; " + prepare.GAME_ANCHOR
                + "\n; " + prepare.BUILD_LINE
                + "\n",
                encoding="utf-8",
            )
            info.write_text(
                info.read_text(encoding="utf-8")
                + "\n; (define frontier ; not active"
                + "\n; (cons! *level-load-list* 'frontier)"
                + "\n; :index #x129"
                + "\n",
                encoding="utf-8",
            )
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(prepare.preflight(project), (False, False))

    def test_patching_uses_active_anchors_not_comment_examples(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = self.make_project(Path(tmp))
            game = project / prepare.GAME_GP
            info = project / prepare.LEVEL_INFO
            game.write_text(
                "; " + prepare.GAME_ANCHOR + "\n" + game.read_text(encoding="utf-8"),
                encoding="utf-8",
            )
            info.write_text(
                "; " + prepare.LEVEL_ANCHOR.replace("\n", " ") + "\n"
                + info.read_text(encoding="utf-8"),
                encoding="utf-8",
            )
            prepare.patch_game_gp(project)
            prepare.patch_level_info(project)
            game_text = game.read_text(encoding="utf-8")
            info_text = info.read_text(encoding="utf-8")
            self.assertEqual(game_text.count(prepare.BUILD_LINE), 1)
            self.assertGreater(game_text.index(prepare.BUILD_LINE), game_text.index(prepare.GAME_ANCHOR, game_text.index(prepare.GAME_ANCHOR) + 1))
            self.assertEqual(info_text.count("(define frontier"), 1)
            self.assertGreater(info_text.index("(define frontier"), info_text.index(prepare.LEVEL_ANCHOR))

    def test_preflight_passes_without_modifying_checkout(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = self.make_project(Path(tmp))
            game = project / prepare.GAME_GP
            info = project / prepare.LEVEL_INFO
            before = (game.read_bytes(), info.read_bytes())
            with contextlib.redirect_stdout(io.StringIO()):
                result = prepare.preflight(project)
            self.assertEqual(result, (False, False))
            self.assertEqual((game.read_bytes(), info.read_bytes()), before)
            self.assertFalse((project / "custom_assets/jak3/levels/frontier").exists())

    def test_optional_asset_dependencies_are_rejected(self):
        import json
        from unittest.mock import patch

        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "frontier-assets"
            source.mkdir()
            descriptor = json.loads((prepare.SOURCE_ASSETS / "frontier.jsonc").read_text(encoding="utf-8"))
            descriptor["textures"] = ["unexpected-texture"]
            (source / "frontier.jsonc").write_text(json.dumps(descriptor), encoding="utf-8")
            (source / "frontier.gd").write_text(
                '("FRONTIER.DGO" ( "frontier.go" ))', encoding="utf-8"
            )
            (source / "frontier.glb").write_bytes(b"placeholder")
            with patch.object(prepare, "SOURCE_ASSETS", source):
                with self.assertRaisesRegex(SystemExit, "must keep textures empty"):
                    prepare.validate_project_assets()

    def test_invalid_dgo_packaging_is_rejected(self):
        from unittest.mock import patch

        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "frontier-assets"
            source.mkdir()
            for filename in ("frontier.jsonc", "frontier.glb"):
                (source / filename).write_bytes((prepare.SOURCE_ASSETS / filename).read_bytes())
            (source / "frontier.gd").write_text(
                '("FRONTIER.DGO" ( "other-level.go" ))', encoding="utf-8"
            )
            with patch.object(prepare, "SOURCE_ASSETS", source):
                with self.assertRaisesRegex(SystemExit, "must package FRONTIER.DGO"):
                    prepare.validate_project_assets()

    def test_partial_game_registration_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = self.make_project(Path(tmp))
            game = project / prepare.GAME_GP
            game.write_text(prepare.BUILD_LINE + "\n" + prepare.GAME_ANCHOR, encoding="utf-8")
            with self.assertRaisesRegex(SystemExit, "partial Frontier registration"):
                prepare.preflight(project)

    def test_used_level_index_is_rejected_before_changes(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = self.make_project(Path(tmp))
            info = project / prepare.LEVEL_INFO
            info.write_text(info.read_text() + "\n(define reserved-level (new 'static 'level-load-info :index #x129))\n", encoding="utf-8")
            with self.assertRaisesRegex(SystemExit, "already used"):
                prepare.preflight(project)
            self.assertFalse((project / "custom_assets/jak3/levels/frontier").exists())

    def test_decimal_equivalent_level_index_is_rejected_before_changes(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = self.make_project(Path(tmp))
            info = project / prepare.LEVEL_INFO
            info.write_text(
                info.read_text(encoding="utf-8")
                + "\n(define reserved-level (new 'static 'level-load-info :index 297))\n",
                encoding="utf-8",
            )
            with self.assertRaisesRegex(SystemExit, "already used"):
                prepare.preflight(project)
            self.assertFalse((project / "custom_assets/jak3/levels/frontier").exists())

    def test_existing_frontier_registration_rejects_duplicate_decimal_index(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = self.make_project(Path(tmp))
            info = project / prepare.LEVEL_INFO
            snippet = (ROOT / "patches/level-info-frontier.gc.txt").read_text(encoding="utf-8")
            info.write_text(
                info.read_text(encoding="utf-8")
                + "\n" + snippet
                + "\n(define reserved-level (new 'static 'level-load-info :index 297))\n",
                encoding="utf-8",
            )
            with self.assertRaisesRegex(SystemExit, "duplicated"):
                prepare.preflight(project)

    def test_inline_index_comment_does_not_count_as_occupied(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = self.make_project(Path(tmp))
            info = project / prepare.LEVEL_INFO
            info.write_text(
                info.read_text() + "\n;; unrelated form ; :index #x129\n",
                encoding="utf-8",
            )
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(prepare.preflight(project), (False, False))

    def test_index_text_inside_string_does_not_count_as_occupied(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = self.make_project(Path(tmp))
            info = project / prepare.LEVEL_INFO
            info.write_text(
                info.read_text() + '\n(define note ":index #x129")\n',
                encoding="utf-8",
            )
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(prepare.preflight(project), (False, False))

    def test_index_comment_does_not_count_as_an_occupied_level(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = self.make_project(Path(tmp))
            info = project / prepare.LEVEL_INFO
            info.write_text(info.read_text() + "\n;; (new 'static 'level-load-info :index #x129) is only a comment\n", encoding="utf-8")
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(prepare.preflight(project), (False, False))

    def test_mismatched_existing_assets_are_never_overwritten(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = self.make_project(Path(tmp))
            destination = project / "custom_assets/jak3/levels/frontier"
            destination.mkdir(parents=True)
            (destination / "frontier.jsonc").write_text("{}", encoding="utf-8")
            with self.assertRaisesRegex(SystemExit, "Refusing to overwrite"):
                prepare.preflight(project)

    def test_successful_staging_is_idempotent_and_backed_up(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = self.make_project(Path(tmp))
            has_build, has_level = prepare.preflight(project)
            self.assertFalse(has_build)
            self.assertFalse(has_level)
            prepare.copy_assets(project)
            prepare.patch_game_gp(project)
            prepare.patch_level_info(project)
            game = project / prepare.GAME_GP
            info = project / prepare.LEVEL_INFO
            self.assertIn(prepare.BUILD_LINE, game.read_text(encoding="utf-8"))
            self.assertIn(prepare.DGO_LINE, game.read_text(encoding="utf-8"))
            self.assertIn("(define frontier", info.read_text(encoding="utf-8"))
            self.assertIn("(cons! *level-load-list* 'frontier)", info.read_text(encoding="utf-8"))
            self.assertTrue(game.with_suffix(game.suffix + ".forgotten-frontier.bak").is_file())
            self.assertTrue(info.with_suffix(info.suffix + ".forgotten-frontier.bak").is_file())
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(prepare.preflight(project), (True, True))


if __name__ == "__main__":
    unittest.main()
