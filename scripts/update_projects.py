#!/usr/bin/env python3
"""Rebuild the projects section of the profile README from the GitHub API.

Selects the owner's public, non-fork, non-archived repositories (excluding the
profile repo itself and any repo tagged with the `no-profile` topic), then:
- renders the radar image `assets/projects.svg`;
- rewrites the block between the PROJECTS:START / PROJECTS:END markers with
  the image and, when there are repos, a linked table.

Only slow-changing fields are rendered (no stars, no push dates), so the
workflow opens a pull request only when the list itself changes.

Usage:
    GITHUB_OWNER=alvaroruiz98 [GITHUB_TOKEN=...] python3 scripts/update_projects.py README.md
"""

from __future__ import annotations

import json
import os
import re
import sys
import urllib.request
from pathlib import Path

import build_assets

START = "<!-- PROJECTS:START -->"
END = "<!-- PROJECTS:END -->"
HIDE_TOPIC = "no-profile"
SVG_PATH = build_assets.ASSETS / "projects.svg"
IMAGE = "![Projects radar: status of released security tools](assets/projects.svg)"


def fetch_repos(owner: str, token: str | None) -> list[dict]:
    url = f"https://api.github.com/users/{owner}/repos?type=owner&sort=created&direction=desc&per_page=100"
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "profile-readme-updater"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    request = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def select(repos: list[dict], owner: str) -> list[dict]:
    return [
        repo
        for repo in repos
        if not repo.get("private")
        and not repo.get("fork")
        and not repo.get("archived")
        and repo["name"].lower() != owner.lower()
        and HIDE_TOPIC not in repo.get("topics", [])
    ]


def cell(value: str | None) -> str:
    return (value or "—").replace("|", "\\|").replace("\n", " ").strip()


def render(repos: list[dict]) -> str:
    if not repos:
        return IMAGE
    lines = [IMAGE, "", "| Project | What it does | Stack |", "| --- | --- | --- |"]
    for repo in repos:
        lines.append(
            f"| [`{cell(repo['name'])}`]({repo['html_url']}) | {cell(repo.get('description'))} "
            f"| {cell(repo.get('language'))} |"
        )
    return "\n".join(lines)


def update(readme: str, block: str) -> str:
    pattern = re.compile(re.escape(START) + r".*?" + re.escape(END), re.DOTALL)
    if not pattern.search(readme):
        raise SystemExit(f"Markers {START} / {END} not found in README")
    return pattern.sub(lambda _: f"{START}\n{block}\n{END}", readme)


def write_if_changed(path: Path, content: str) -> bool:
    if path.exists() and path.read_text(encoding="utf-8") == content:
        return False
    path.write_text(content, encoding="utf-8")
    return True


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit("Usage: update_projects.py README.md")
    owner = os.environ.get("GITHUB_OWNER")
    if not owner:
        raise SystemExit("GITHUB_OWNER is not set")
    readme_path = Path(sys.argv[1])
    repos = select(fetch_repos(owner, os.environ.get("GITHUB_TOKEN")), owner)

    readme = update(readme_path.read_text(encoding="utf-8"), render(repos))
    changed = write_if_changed(readme_path, readme)
    changed |= write_if_changed(SVG_PATH, build_assets.build_projects(repos))
    print(f"Projects section {'updated' if changed else 'unchanged'} ({len(repos)} repos)")


if __name__ == "__main__":
    main()
