"""Tests for scripts/update_projects.py."""

from __future__ import annotations

import sys
import unittest
import xml.dom.minidom
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import build_assets as ba  # noqa: E402
import update_projects as up  # noqa: E402

OWNER = "alvaroruiz98"


def repo(name: str, **extra) -> dict:
    data = {
        "name": name,
        "html_url": f"https://github.com/{OWNER}/{name}",
        "description": f"{name} description",
        "language": "Python",
        "stargazers_count": 0,
        "created_at": "2027-01-01T00:00:00Z",
        "topics": [],
        "private": False,
        "fork": False,
        "archived": False,
    }
    data.update(extra)
    return data


class SelectTests(unittest.TestCase):
    def test_keeps_public_owned_repos(self) -> None:
        self.assertEqual([r["name"] for r in up.select([repo("tool")], OWNER)], ["tool"])

    def test_drops_private_forks_archived_profile_and_hidden(self) -> None:
        repos = [
            repo("secret", private=True),
            repo("fork", fork=True),
            repo("old", archived=True),
            repo(OWNER.upper()),
            repo("hidden", topics=[up.HIDE_TOPIC]),
        ]
        self.assertEqual(up.select(repos, OWNER), [])


class RenderTests(unittest.TestCase):
    def test_empty_shows_only_radar(self) -> None:
        self.assertEqual(up.render([]), up.IMAGE)

    def test_table_links_repos_without_volatile_fields(self) -> None:
        block = up.render([repo("a", stargazers_count=42)])
        self.assertTrue(block.startswith(up.IMAGE))
        self.assertIn(f"| [`a`](https://github.com/{OWNER}/a) | a description | Python |", block)
        self.assertNotIn("42", block)

    def test_escapes_pipes_and_fills_missing_fields(self) -> None:
        block = up.render([repo("x", description="a | b\nc", language=None)])
        self.assertIn("| a \\| b c | — |", block)


class RadarTests(unittest.TestCase):
    def test_empty_radar(self) -> None:
        svg = ba.build_projects([])
        xml.dom.minidom.parseString(svg)
        self.assertIn("UNDER ANALYSIS", svg)
        self.assertIn("0 repositories", svg)

    def test_populated_radar(self) -> None:
        repos = [
            repo("old-tool", created_at="2027-01-01T00:00:00Z"),
            repo("new-tool", language="Go", created_at="2027-06-01T00:00:00Z"),
        ]
        svg = ba.build_projects(repos)
        xml.dom.minidom.parseString(svg)
        self.assertIn("MONITORING", svg)
        self.assertIn("2 repositories", svg)
        self.assertIn("new-tool", svg)
        self.assertNotIn("clipPath", svg)

    def test_blips_are_capped(self) -> None:
        svg = ba.build_projects([repo(f"r{i}") for i in range(20)])
        self.assertEqual(svg.count('r="3.5"'), ba.MAX_BLIPS)


class UpdateTests(unittest.TestCase):
    def test_replaces_only_marked_block(self) -> None:
        readme = f"head\n{up.START}\nold\n{up.END}\ntail\n"
        self.assertEqual(up.update(readme, "new"), f"head\n{up.START}\nnew\n{up.END}\ntail\n")

    def test_missing_markers_fail(self) -> None:
        with self.assertRaises(SystemExit):
            up.update("no markers here", "new")

    def test_real_readme_has_markers(self) -> None:
        readme = (Path(__file__).resolve().parent.parent / "README.md").read_text(encoding="utf-8")
        self.assertEqual(readme.count(up.START), 1)
        self.assertEqual(readme.count(up.END), 1)


if __name__ == "__main__":
    unittest.main()
