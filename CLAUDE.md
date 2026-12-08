# alvaroruiz98 — GitHub profile README

Special repository: its `README.md` is rendered as the front page of the
GitHub profile `github.com/alvaroruiz98`. Public repo.

## Purpose
- Present the owner as a cybersecurity profile (incident response, threat
  hunting, malware analysis, forensics) and security tooling developer.
- List public repos as they are created (automated, see below).

## Structure
- `README.md` — the profile page. The only file GitHub renders on the profile.
- `assets/*.svg` — animated header and career timeline. Generated: never
  edit by hand.
- `scripts/build_assets.py` — regenerates them: `python3 scripts/build_assets.py`.
  SMIL only on opacity/transform/attributes; animated clip paths break in WebKit.
- `scripts/update_projects.py` — from the GitHub API, rewrites the block
  between the `PROJECTS:START/END` markers (radar image + linked table) and
  `assets/projects.svg` (radar). No volatile fields (stars, push dates).
- `.github/workflows/update-projects.yml` — runs that script daily and opens
  a PR from `docs/update-projects-list`, then dispatches CI on it.
- `.github/workflows/ci.yml` — `checks` job: `ruff check .` and
  `python3 -m unittest discover -s tests`. Required to merge into `main`.
- `tests/` — stdlib `unittest`; also fails if `assets/` is stale.
- `docs/PLAN.md` — decisions, scope and pending items. Read it first.
- `CHANGELOG.md` — Keep a Changelog format.

## Content rules
- English only. Cybersecurity-only profile: never describe or list
  non-security IT roles. Never name the current employer.
- Style: cyber/terminal look with variety: hex-numbered headings
  (`0x01`), animated SVGs, a phase table, GitHub alerts, task lists and
  console blocks. Not every section looks the same.
- Dynamic parts are self-hosted in this repo (animated SVG in `assets/`,
  GitHub Actions). No third-party widget services (stats cards, trophies,
  visitor counters, typing-SVG hosts) unless explicitly requested.
- Max one badge (contact).
- No personal data beyond what the owner approves for public contact.
  No phone numbers, home address or real IPs.
- Only link repos that are public and exist; never placeholder links.
  A public repo is hidden from the list with the topic `no-profile`.

## Workflow
- Preview locally before committing; check light and dark themes on GitHub
  after publishing.
- Never `git push` without explicit approval.
- Exception: PRs opened by the projects bot auto-merge when `checks` pass.
- Repo settings in place: auto-merge on, branches deleted on merge, Actions
  must be pinned to full commit SHAs (new actions: pin `@<sha> # vX.Y.Z`).
