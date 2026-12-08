#!/usr/bin/env python3
"""Rewrite the projects block of the profile README from the GitHub API.

Lists the owner's public, non-fork, non-archived repositories (excluding the
profile repo itself and any repo tagged with the `no-profile` topic) between
the PROJECTS:START / PROJECTS:END markers.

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

START = "<!-- PROJECTS:START -->"
END = "<!-- PROJECTS:END -->"
HIDE_TOPIC = "no-profile"
PROMPT = "analyst@ir-lab:~$"

EMPTY_BLOCK = f"""```console
{PROMPT} ls ./projects
ls: ./projects: currently under analysis
First repos will be released once they pass detonation.
```"""


def fetch_repos(owner: str, token: str | None) -> list[dict]:
    url = f"https://api.github.com/users/{owner}/repos?type=owner&sort=pushed&per_page=100"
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
        return EMPTY_BLOCK
    count = len(repos)
    lines = [
        "```console",
        f"{PROMPT} ls ./projects | wc -l",
        f"{count}",
        "```",
        "",
        "| Project | Description | Stack | ★ |",
        "| --- | --- | --- | --- |",
    ]
    for repo in repos:
        lines.append(
            f"| [{cell(repo['name'])}]({repo['html_url']}) | {cell(repo.get('description'))} "
            f"| {cell(repo.get('language'))} | {repo.get('stargazers_count', 0)} |"
        )
    return "\n".join(lines)


def update(readme: str, block: str) -> str:
    pattern = re.compile(re.escape(START) + r".*?" + re.escape(END), re.DOTALL)
    if not pattern.search(readme):
        raise SystemExit(f"Markers {START} / {END} not found in README")
    return pattern.sub(lambda _: f"{START}\n{block}\n{END}", readme)


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit("Usage: update_projects.py README.md")
    owner = os.environ.get("GITHUB_OWNER")
    if not owner:
        raise SystemExit("GITHUB_OWNER is not set")
    path = Path(sys.argv[1])
    repos = select(fetch_repos(owner, os.environ.get("GITHUB_TOKEN")), owner)
    original = path.read_text(encoding="utf-8")
    updated = update(original, render(repos))
    if updated != original:
        path.write_text(updated, encoding="utf-8")
        print(f"Projects block updated ({len(repos)} repos)")
    else:
        print("Projects block unchanged")


if __name__ == "__main__":
    main()
