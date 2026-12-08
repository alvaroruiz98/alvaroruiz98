# Plan — GitHub profile README

## Goal
Turn the profile README into a concise, professional landing page that
presents the owner as:
- a cybersecurity practitioner: threat hunting, CTFs, malware analysis and
  digital forensics;
- a developer of security tools published on GitHub.

## Scope
- In scope: `README.md` of `alvaroruiz98/alvaroruiz98`, kept up to date as
  new public repos appear.
- Out of scope (future, separate projects under `~/projects/portfolio/`):
  personal website and CV.

## Decisions
- Language: English.
- Tone: sober and professional; minimal badges, no decorative widgets.
- Projects section links only to repos that exist and are public. Right now
  there are none besides this one, so the section starts as a short
  "coming soon"-style line or is omitted until the first repo is published.
- Versioning: SemVer tags `vX.Y.Z`, changes in `CHANGELOG.md`
  (Keep a Changelog). First published README = `v1.0.0`.
- No push without explicit approval.

## Current state (2026-12-08, v1.5.0)
- Profile live: animated terminal header, `0x01`–`0x06` sections, animated
  timeline and projects radar. GitHub profile name, bio and location set.
- GitHub Flow in place: `main` protected (PR + `checks` + squash only),
  branches auto-deleted on merge, Actions pinned to SHAs (enforced).
- Projects bot: daily, opens a PR when the public repo list changes, runs
  CI on it and auto-merges when `checks` passes (owner-approved exception to
  the "merge needs my OK" rule, only for this bot).
- First real test of the bot happens with the first public repo: check
  that the PR gets `checks` and auto-merges.

## Original README structure (v1.0.0, historical)
1. **Header** — name and one-line headline
   (e.g. "Cybersecurity · Threat Hunting · Malware Analysis · DFIR").
2. **About** — 2–4 sentences: focus areas, current role or background,
   what drives the work.
3. **Focus areas** — short bullet list: threat hunting, malware analysis,
   digital forensics, CTFs, security tooling.
4. **Projects** — table or list of public repos (name, one-line
   description). Empty/omitted until the first repo exists.
5. **Toolbox** — plain-text list of key tools and languages (no logo walls).
6. **Certifications & education** — only if the owner wants them public.
7. **Contact** — 1–3 links (e.g. LinkedIn, professional email, blog).

## Decisions (2026-12-08, from owner answers)
- Keep the `alvaroruiz98` handle (no rename). Display name: "Alvaro Ruiz Cordoba".
- Headline: "Cybersecurity Engineer · Monitoring & Incident Response".
- Do not name the current employer; describe it generically. Past employers
  are not named either; the full history lives on LinkedIn.
- Location: country only ("Spain").
- Focus: a balanced mix (IR/DFIR, hunting, malware analysis, automation).
- Toolbox: short list based on the owner's own bio line; Splunk as main SIEM.
- Contact: LinkedIn only (ASCII URL, no accents).
- Projects: playful "coming soon" line until the first public repo exists.
- Personal email and phone from the CV are never used.
- Profile is cybersecurity-only: IT support years count toward "5+ years in
  IT and cybersecurity" but are never described or listed in the timeline.
- Java dropped (barely used). Splunk cert: Splunk Core Certified Power User.
- Style: "cyber/terminal" look built only with GFM code blocks (console
  prompt, incident-ticket timeline, YAML toolbox, checklist certs); one
  shields.io badge for LinkedIn. No external widgets.
- v1.1.0: owner asked for dynamic content. Chosen: self-hosted animated SVG
  terminal header and a daily Action that lists public repos (opt-out with
  topic `no-profile`). Third-party stats cards rejected: with no public repos
  they would look empty, and they depend on external hosts.

- v1.3.0: GitHub Flow from now on (no direct pushes to `main`). `main` is
  protected by a ruleset: PR required, `checks` must pass, squash merge only,
  no force push or deletion. The projects bot opens PRs instead of pushing.

## Ideas for later
- Once there are public repos: per-language breakdown or a "latest release"
  line rendered by the same Action.
- Scheduled workflows stop after 60 days without repo activity: re-enable
  from the Actions tab if that happens.

## Pending
- CTF profiles (HTB, THM, CTFtime): add once the owner starts. Low priority.
- New certifications: add as they are obtained.

## Open questions for the owner (historical, answered above)
- Name to display (full name, short name or handle only)?
- Headline / current role (student, analyst, SOC, IR, researcher, other)?
- Education and certifications to show (and in-progress ones)?
- Relevant experience to mention (roles, years, sectors) or keep generic?
- CTF platforms and profiles to link (HTB, THM, CTFtime team, etc.)?
- Main tools and languages to list?
- Contact channels to make public?
- What to highlight most: hands-on DFIR/hunting, tool development, or CTFs?
- Anything to avoid mentioning (employer, location)?
