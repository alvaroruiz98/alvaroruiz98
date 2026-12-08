#!/usr/bin/env python3
"""Generate the animated SVG assets used in the profile README.

Every image is a self-contained SVG animated with SMIL (<set>, <animate>),
so it plays inside GitHub's <img> rendering without scripts or third-party
services. Only opacity/transform/attribute animations are used: animated
clip paths are not reliable in WebKit.

Usage:
    python3 scripts/build_assets.py
"""

from __future__ import annotations

import math
from collections import Counter
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

# --- Shared layout ----------------------------------------------------------
WIDTH = 660
TITLE_H = 36
PAD_X = 24
FONT = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"

# --- Palette (GitHub dark) --------------------------------------------------
BG = "#0d1117"
BAR = "#161b22"
BORDER = "#30363d"
TEXT = "#e6edf3"
MUTED = "#8b949e"
GREEN = "#3fb950"
BLUE = "#58a6ff"
CYAN = "#39c5cf"
YELLOW = "#d29922"

Span = tuple[str, str, bool]  # (text, color, bold)


def fmt(seconds: float) -> str:
    return f"{seconds:.2f}s"


def appear(begin: float) -> str:
    """Switch an element (created with opacity="0") on at a given time."""
    return f'<set attributeName="opacity" to="1" begin="{fmt(begin)}" fill="freeze"/>'


def blink(begin: float, peak: float = 0.85) -> str:
    return (
        f'<animate attributeName="opacity" values="{peak};0" calcMode="discrete" '
        f'dur="1.1s" begin="{fmt(begin)}" repeatCount="indefinite"/>'
    )


def spans(items: list[Span]) -> str:
    out = []
    for text, color, bold in items:
        weight = ' font-weight="700"' if bold else ""
        out.append(f'<tspan fill="{color}"{weight}>{escape(text)}</tspan>')
    return "".join(out)


def window(height: int, title: str, label: str, desc: str, body: list[str]) -> str:
    """Wrap content in a macOS-style terminal window with subtle scanlines."""
    w = WIDTH
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{height}" viewBox="0 0 {w} {height}" role="img" aria-labelledby="t d">
<title id="t">{escape(label)}</title>
<desc id="d">{escape(desc)}</desc>
<defs><pattern id="scan" width="4" height="3" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="#ffffff" opacity="0.025"/></pattern></defs>
<rect x="0.5" y="0.5" width="{w - 1}" height="{height - 1}" rx="10" fill="{BG}" stroke="{BORDER}"/>
<path d="M0.5 {TITLE_H} V10.5 a10 10 0 0 1 10 -10 H{w - 10.5} a10 10 0 0 1 10 10 V{TITLE_H} Z" fill="{BAR}"/>
<line x1="0.5" y1="{TITLE_H}" x2="{w - 0.5}" y2="{TITLE_H}" stroke="{BORDER}"/>
<circle cx="22" cy="{TITLE_H / 2}" r="6" fill="#ff5f56"/>
<circle cx="42" cy="{TITLE_H / 2}" r="6" fill="#ffbd2e"/>
<circle cx="62" cy="{TITLE_H / 2}" r="6" fill="#27c93f"/>
<text x="{w / 2}" y="{TITLE_H / 2 + 4.5}" fill="{MUTED}" font-family="{FONT}" font-size="13" text-anchor="middle">{escape(title)}</text>
<g font-family="{FONT}">
{chr(10).join(body)}
</g>
<rect x="1" y="{TITLE_H + 1}" width="{w - 2}" height="{height - TITLE_H - 2}" rx="9" fill="url(#scan)" pointer-events="none"/>
</svg>
"""


# --- Terminal header --------------------------------------------------------
T_FONT = 15
T_CHAR_W = T_FONT * 0.6  # Advance width of common monospace fonts.
T_LINE_H = 24
T_FIRST_BASELINE = TITLE_H + 32
T_BOTTOM_PAD = 20
START_DELAY = 0.6
PRE_TYPE = 0.35
PER_CHAR = 0.07
POST_TYPE = 0.35
OUT_STEP = 0.15
STATUS_STEP = 0.3

PROMPT: list[Span] = [("analyst@ir-lab", GREEN, True), (":", TEXT, False), ("~", BLUE, True), ("$ ", TEXT, False)]
PROMPT_LEN = sum(len(text) for text, _, _ in PROMPT)


def status(label: str, state: str = "online") -> list[Span]:
    dots = " " + "." * (34 - len(label)) + " "
    return [("[+] ", GREEN, True), (label, TEXT, False), (dots, MUTED, False), (state, GREEN, True)]


TERMINAL_SCRIPT: list[tuple] = [
    ("cmd", "whoami"),
    ("out", [("Alvaro Ruiz Cordoba", TEXT, True)], OUT_STEP),
    ("cmd", "cat role.txt"),
    ("out", [("Cybersecurity Engineer · Monitoring & Incident Response", CYAN, False)], OUT_STEP),
    ("cmd", "./triage.sh --profile"),
    ("out", status("Incident response & forensics"), STATUS_STEP),
    ("out", status("Threat hunting & detection"), STATUS_STEP),
    ("out", status("Malware analysis"), STATUS_STEP),
    ("out", status("Automation & hardening"), STATUS_STEP),
    ("out", [("[*] ", YELLOW, True), ("Profile loaded. Ready for the next incident.", MUTED, False)], STATUS_STEP),
    ("idle",),
]


def cursor(x: float, y: float, inner: str) -> str:
    return (
        f'<rect x="{x:.1f}" y="{y}" width="{T_CHAR_W:.1f}" height="{T_FONT + 3}" '
        f'fill="{TEXT}" opacity="0">{inner}</rect>'
    )


def build_terminal() -> str:
    body: list[str] = [f'<g font-size="{T_FONT}">']
    t = START_DELAY
    cmd_x = PAD_X + PROMPT_LEN * T_CHAR_W

    for index, step in enumerate(TERMINAL_SCRIPT):
        y = T_FIRST_BASELINE + index * T_LINE_H
        kind = step[0]

        if kind == "out":
            _, items, delay = step
            body.append(f'<text x="{PAD_X}" y="{y}" opacity="0" xml:space="preserve">{spans(items)}{appear(t)}</text>')
            t += delay
            continue

        body.append(f'<text x="{PAD_X}" y="{y}" opacity="0" xml:space="preserve">{spans(PROMPT)}{appear(t)}</text>')
        cursor_y = y - T_FONT + 2

        if kind == "idle":
            body.append(cursor(cmd_x, cursor_y, blink(t + POST_TYPE)))
            continue

        # Type the command one character at a time: each glyph is its own
        # element revealed at its own time (works in every browser).
        command = step[1]
        n = len(command)
        type_start = t + PRE_TYPE
        for i, char in enumerate(command):
            if char == " ":
                continue
            x = cmd_x + i * T_CHAR_W
            body.append(
                f'<text x="{x:.1f}" y="{y}" fill="{TEXT}" opacity="0">'
                f"{escape(char)}{appear(type_start + (i + 1) * PER_CHAR)}</text>"
            )

        type_dur = (n + 1) * PER_CHAR
        key_times = ";".join(f"{i / (n + 1):.4f}" for i in range(n + 1))
        x_values = ";".join(f"{cmd_x + i * T_CHAR_W:.1f}" for i in range(n + 1))
        done = type_start + type_dur
        body.append(
            cursor(
                cmd_x,
                cursor_y,
                f"{appear(t)}"
                f'<set attributeName="opacity" to="0" begin="{fmt(done + POST_TYPE)}" fill="freeze"/>'
                f'<animate attributeName="x" values="{x_values}" keyTimes="{key_times}" calcMode="discrete" '
                f'begin="{fmt(type_start)}" dur="{fmt(type_dur)}" fill="freeze"/>',
            )
        )
        t = done + POST_TYPE

    body.append("</g>")
    height = T_FIRST_BASELINE + (len(TERMINAL_SCRIPT) - 1) * T_LINE_H + T_BOTTOM_PAD
    return window(
        height,
        "analyst@ir-lab: ~ — zsh",
        "Alvaro Ruiz Cordoba — Cybersecurity Engineer",
        "Animated terminal: whoami prints Alvaro Ruiz Cordoba, Cybersecurity Engineer, Monitoring and "
        "Incident Response. Focus: incident response and forensics, threat hunting and detection, "
        "malware analysis, automation and hardening.",
        body,
    )


# --- Career timeline --------------------------------------------------------
# (opened, closed, role, team, active)
TIMELINE = [
    ("2026-09", "now", "Cybersecurity Engineer", "Monitoring & Incident Response", True),
    ("2026-03", "2026-09", "Cyber Security Analyst", "Incident Response · CSIRT", False),
    ("2024-10", "2026-03", "Operational Security Engineer", "Advanced Malware Protection", False),
    ("2022-12", "2024-10", "SOC Analyst L1 → L2", "Managed Detection & Response", False),
]
ROW_H = 60
FIRST_ROW = TITLE_H + 38
LINE_X = 112
CONTENT_X = 136
ROW_START = 0.4
ROW_STEP = 0.35


def chip(cy: float, active: bool) -> str:
    label = "ACTIVE" if active else "CLOSED"
    w, h = 72, 20
    x = WIDTH - PAD_X - w
    if active:
        box = f'<rect x="{x}" y="{cy - h / 2}" width="{w}" height="{h}" rx="10" fill="{GREEN}" fill-opacity="0.15" stroke="{GREEN}"/>'
        color = GREEN
    else:
        box = f'<rect x="{x}" y="{cy - h / 2}" width="{w}" height="{h}" rx="10" fill="none" stroke="{BORDER}"/>'
        color = MUTED
    return (
        f'{box}<text x="{x + w / 2}" y="{cy + 4}" fill="{color}" font-size="11" font-weight="700" '
        f'letter-spacing="1" text-anchor="middle">{label}</text>'
    )


def build_timeline() -> str:
    body: list[str] = []
    rows = len(TIMELINE)
    footer_cy = FIRST_ROW + rows * ROW_H - 6
    line_len = footer_cy - FIRST_ROW
    line_dur = ROW_START + rows * ROW_STEP

    body.append(
        f'<line x1="{LINE_X}" y1="{FIRST_ROW}" x2="{LINE_X}" y2="{footer_cy}" stroke="{BORDER}" stroke-width="2" '
        f'stroke-dasharray="{line_len}" stroke-dashoffset="{line_len}">'
        f'<animate attributeName="stroke-dashoffset" from="{line_len}" to="0" begin="0.2s" dur="{fmt(line_dur)}" fill="freeze"/>'
        f"</line>"
    )

    for i, (opened, closed, role, team, active) in enumerate(TIMELINE):
        cy = FIRST_ROW + i * ROW_H
        begin = ROW_START + i * ROW_STEP
        parts = [
            f'<text x="{PAD_X}" y="{cy + 5}" fill="{TEXT if active else MUTED}" font-size="13" font-weight="700">{opened}</text>',
            f'<text x="{PAD_X}" y="{cy + 23}" fill="{MUTED}" font-size="12">→ {closed}</text>',
            f'<text x="{CONTENT_X}" y="{cy + 5}" fill="{TEXT}" font-size="15" font-weight="700">{escape(role)}</text>',
            f'<text x="{CONTENT_X}" y="{cy + 24}" fill="{CYAN if active else MUTED}" font-size="13">{escape(team)}</text>',
            chip(cy, active),
        ]
        if active:
            parts.append(
                f'<circle cx="{LINE_X}" cy="{cy}" r="6" fill="none" stroke="{GREEN}" stroke-width="2">'
                f'<animate attributeName="r" values="6;16" dur="1.8s" begin="{fmt(begin + 0.4)}" repeatCount="indefinite"/>'
                f'<animate attributeName="stroke-opacity" values="0.8;0" dur="1.8s" begin="{fmt(begin + 0.4)}" repeatCount="indefinite"/>'
                f"</circle>"
                f'<circle cx="{LINE_X}" cy="{cy}" r="6" fill="{GREEN}"/>'
            )
        else:
            parts.append(f'<circle cx="{LINE_X}" cy="{cy}" r="5" fill="{BG}" stroke="{MUTED}" stroke-width="2"/>')

        body.append(
            f'<g opacity="0">'
            f'<animate attributeName="opacity" from="0" to="1" begin="{fmt(begin)}" dur="0.4s" fill="freeze"/>'
            f'<animateTransform attributeName="transform" type="translate" from="-10 0" to="0 0" '
            f'begin="{fmt(begin)}" dur="0.4s" fill="freeze"/>'
            f"{''.join(parts)}</g>"
        )

    end = ROW_START + rows * ROW_STEP
    tail = "tail -f career.log — waiting for the next event "
    # The cursor is a glyph inside the same <text>, so it always sits right
    # after the last character whatever font the viewer ends up using.
    body.append(
        f'<g opacity="0">{appear(end)}'
        f'<circle cx="{LINE_X}" cy="{footer_cy}" r="3" fill="{MUTED}"/>'
        f'<text x="{CONTENT_X}" y="{footer_cy + 4}" fill="{MUTED}" font-size="13" xml:space="preserve">{escape(tail)}'
        f'<tspan fill-opacity="0">█<animate attributeName="fill-opacity" values="0.85;0" calcMode="discrete" '
        f'dur="1.1s" begin="{fmt(end + 0.2)}" repeatCount="indefinite"/></tspan></text>'
        f"</g>"
    )

    height = footer_cy + 26
    roles = "; ".join(f"{o} to {c}: {r}, {t}" for o, c, r, t, _ in TIMELINE)
    return window(height, "career.log — tail -f", "Career timeline", f"Career timeline. {roles}.", body)


# --- Projects radar ---------------------------------------------------------
# Built from GitHub data by scripts/update_projects.py, not by main() below.
RADAR_R = 64
RADAR_CX = PAD_X + RADAR_R + 8
SWEEP_DUR = 4.0
PANEL_X = 200
LABEL_W = 96
MAX_BLIPS = 8


def blips(count: int, cy: float) -> list[tuple[float, float, float]]:
    """Deterministic (angle, x, y) positions spread with the golden angle."""
    points = []
    for i in range(count):
        angle = (25 + i * 137.508) % 360
        dist = RADAR_R * (0.3 + 0.55 * ((i * 0.618) % 1))
        rad = math.radians(angle)
        points.append((angle, RADAR_CX + dist * math.cos(rad), cy + dist * math.sin(rad)))
    return points


def build_projects(repos: list[dict]) -> str:
    height = TITLE_H + 2 * RADAR_R + 48
    cx, cy, r = RADAR_CX, TITLE_H + (height - TITLE_H) / 2, RADAR_R

    if repos:
        status_text, color = "MONITORING", GREEN
        languages = Counter(repo["language"] for repo in repos if repo.get("language"))
        newest = max(repos, key=lambda repo: repo.get("created_at") or "")["name"]
        count = len(repos)
        rows = [
            ("RELEASED", f"{count} {'repository' if count == 1 else 'repositories'}"),
            ("STACK", " · ".join(name for name, _ in languages.most_common(3)) or "—"),
            ("NEWEST", newest[:32]),
        ]
        points = blips(min(count, MAX_BLIPS), cy)
    else:
        status_text, color = "UNDER ANALYSIS", YELLOW
        rows = [
            ("RELEASED", "0 repositories"),
            ("PIPELINE", "security tools · automation · DFIR"),
            ("ETA", "once they pass detonation"),
        ]
        points = blips(3, cy)

    # Radar: rings, crosshair, rotating sweep and blips lit as the sweep passes.
    end_x = cx + r * math.cos(math.radians(-40))
    end_y = cy + r * math.sin(math.radians(-40))
    body = [
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{GREEN}" fill-opacity="0.04" stroke="{GREEN}" stroke-opacity="0.45"/>',
        *(
            f'<circle cx="{cx}" cy="{cy}" r="{r * k / 3:.1f}" fill="none" stroke="{GREEN}" stroke-opacity="0.2"/>'
            for k in (1, 2)
        ),
        f'<line x1="{cx - r}" y1="{cy}" x2="{cx + r}" y2="{cy}" stroke="{GREEN}" stroke-opacity="0.2"/>',
        f'<line x1="{cx}" y1="{cy - r}" x2="{cx}" y2="{cy + r}" stroke="{GREEN}" stroke-opacity="0.2"/>',
        f"<g>"
        f'<path d="M{cx} {cy} L{cx + r} {cy} A{r} {r} 0 0 0 {end_x:.1f} {end_y:.1f} Z" fill="{GREEN}" fill-opacity="0.18"/>'
        f'<line x1="{cx}" y1="{cy}" x2="{cx + r}" y2="{cy}" stroke="{GREEN}" stroke-opacity="0.9" stroke-width="2"/>'
        f'<animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" '
        f'dur="{fmt(SWEEP_DUR)}" repeatCount="indefinite"/></g>',
        f'<circle cx="{cx}" cy="{cy}" r="3" fill="{GREEN}"/>',
    ]
    for angle, x, y in points:
        body.append(
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.5" fill="{color}" opacity="0.15">'
            f'<animate attributeName="opacity" values="1;0.15" dur="{fmt(SWEEP_DUR)}" '
            f'begin="{fmt(angle / 360 * SWEEP_DUR)}" repeatCount="indefinite"/></circle>'
        )

    # Status panel.
    top = cy - 39
    label = f'fill="{MUTED}" font-size="11" font-weight="700" letter-spacing="1.5"'
    body.append(f'<text x="{PANEL_X}" y="{top + 4}" {label}>STATUS</text>')
    body.append(
        f'<circle cx="{PANEL_X + LABEL_W + 5}" cy="{top}" r="5" fill="{color}">'
        f'<animate attributeName="opacity" values="1;0.25;1" dur="1.6s" repeatCount="indefinite"/></circle>'
        f'<text x="{PANEL_X + LABEL_W + 18}" y="{top + 5}" fill="{color}" font-size="14" font-weight="700" '
        f'letter-spacing="1">{status_text}</text>'
    )
    for i, (name, value) in enumerate(rows, start=1):
        y = top + i * 26 + 4
        body.append(f'<text x="{PANEL_X}" y="{y}" {label}>{name}</text>')
        body.append(f'<text x="{PANEL_X + LABEL_W}" y="{y}" fill="{TEXT}" font-size="13">{escape(value)}</text>')

    summary = "; ".join(f"{name.lower()}: {value}" for name, value in rows)
    return window(
        height,
        "detonation-chamber — ~/projects",
        "Projects radar",
        f"Projects radar. Status: {status_text.lower()}; {summary}.",
        body,
    )


def main() -> None:
    ASSETS.mkdir(exist_ok=True)
    for name, svg in (("terminal.svg", build_terminal()), ("timeline.svg", build_timeline())):
        path = ASSETS / name
        path.write_text(svg, encoding="utf-8")
        print(f"Wrote {path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
