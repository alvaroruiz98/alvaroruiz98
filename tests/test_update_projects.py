"""Tests for scripts/update_projects.py."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import update_projects as up  # noqa: E402

OWNER = "alvaroruiz98"


def repo(name: str, **extra) -> dict:
    data = {
        "name": name,
        "html_url": f"https://github.com/{OWNER}/{name}",
        "description": f"{name} description",
        "language": "Python",
        "stargazers_count": 0,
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
    def test_empty_keeps_placeholder(self) -> None:
        self.assertEqual(up.render([]), up.EMPTY_BLOCK)

    def test_table_lists_repos_and_count(self) -> None:
        block = up.render([repo("a"), repo("b")])
        self.assertIn("ls ./projects | wc -l\n2\n", block)
        self.assertIn(f"| [a](https://github.com/{OWNER}/a) | a description | Python | 0 |", block)

    def test_escapes_pipes_and_fills_missing_fields(self) -> None:
        block = up.render([repo("x", description="a | b\nc", language=None)])
        self.assertIn("| a \\| b c | — |", block)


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
