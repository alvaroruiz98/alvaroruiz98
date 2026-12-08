"""Tests for scripts/build_assets.py."""

from __future__ import annotations

import sys
import unittest
import xml.dom.minidom
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import build_assets as ba  # noqa: E402


class AssetTests(unittest.TestCase):
    def setUp(self) -> None:
        self.svgs = {"terminal": ba.build_terminal(), "timeline": ba.build_timeline()}

    def test_svgs_are_valid_xml(self) -> None:
        for name, svg in self.svgs.items():
            with self.subTest(name=name):
                xml.dom.minidom.parseString(svg)

    def test_no_animated_clip_paths(self) -> None:
        # Regression: WebKit ignores animated clip paths and showed commands
        # before they were typed.
        for name, svg in self.svgs.items():
            with self.subTest(name=name):
                self.assertNotIn("clipPath", svg)

    def test_commands_are_typed_char_by_char(self) -> None:
        dom = xml.dom.minidom.parseString(self.svgs["terminal"])
        single_chars = {
            node.firstChild.data
            for node in dom.getElementsByTagName("text")
            if node.firstChild is not None
            and node.firstChild.nodeType == node.TEXT_NODE
            and len(node.firstChild.data) == 1
        }
        for step in ba.TERMINAL_SCRIPT:
            if step[0] == "cmd":
                with self.subTest(command=step[1]):
                    self.assertTrue(set(step[1].replace(" ", "")) <= single_chars)

    def test_timeline_lists_every_role(self) -> None:
        for _, _, role, _, _ in ba.TIMELINE:
            with self.subTest(role=role):
                self.assertIn(role, self.svgs["timeline"])

    def test_committed_assets_are_up_to_date(self) -> None:
        for name, svg in self.svgs.items():
            with self.subTest(name=name):
                committed = (ba.ASSETS / f"{name}.svg").read_text(encoding="utf-8")
                self.assertEqual(committed, svg, "Run: python3 scripts/build_assets.py")


if __name__ == "__main__":
    unittest.main()
