#!/usr/bin/env python3
"""Generate the animated terminal header used in the profile README.

The output is a self-contained SVG animated with SMIL, so it plays inside
GitHub's <img> rendering without scripts or third-party services.

Usage:
    python3 scripts/build_terminal_svg.py [output_path]
"""

from __future__ import annotations

import sys
from pathlib import Path
from xml.sax.saxutils import escape

# --- Layout -----------------------------------------------------------------
WIDTH = 660
FONT_SIZE = 15
CHAR_W = FONT_SIZE * 0.6  # Advance width of common monospace fonts.
LINE_H = 24
PAD_X = 24
TITLE_H = 36
FIRST_BASELINE = TITLE_H + 32
BOTTOM_PAD = 20

# --- Timing (seconds) -------------------------------------------------------
START_DELAY = 0.6
PRE_TYPE = 0.35  # Pause after the prompt appears, before typing.
PER_CHAR = 0.07  # Typing speed.
POST_TYPE = 0.35  # Pause after the command, before its output.
OUT_STEP = 0.15  # Delay between plain output lines.
STATUS_STEP = 0.3  # Delay between status lines.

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

FONT = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"

PROMPT = [("analyst@ir-lab", GREEN, True), (":", TEXT, False), ("~", BLUE, True), ("$ ", TEXT, False)]
PROMPT_LEN = sum(len(text) for text, _, _ in PROMPT)

Span = tuple[str, str, bool]  # (text, color, bold)


def status(label: str, state: str = "online") -> list[Span]:
    dots = " " + "." * (34 - len(label)) + " "
    return [("[+] ", GREEN, True), (label, TEXT, False), (dots, MUTED, False), (state, GREEN, True)]


# Each entry: ("cmd", command) or ("out", spans, step_delay) or ("idle",).
SCRIPT: list[tuple] = [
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


def fmt(seconds: float) -> str:
    return f"{seconds:.2f}s"


def render_spans(spans: list[Span]) -> str:
    parts = []
    for text, color, bold in spans:
        weight = ' font-weight="700"' if bold else ""
        parts.append(f'<tspan fill="{color}"{weight}>{escape(text)}</tspan>')
    return "".join(parts)


def appear(begin: float) -> str:
    return f'<set attributeName="opacity" to="1" begin="{fmt(begin)}" fill="freeze"/>'


def build() -> str:
    body: list[str] = []
    defs: list[str] = []
    t = START_DELAY
    cmd_x = PAD_X + PROMPT_LEN * CHAR_W

    for index, step in enumerate(SCRIPT):
        y = FIRST_BASELINE + index * LINE_H
        kind = step[0]

        if kind == "out":
            _, spans, delay = step
            body.append(
                f'<text x="{PAD_X}" y="{y}" opacity="0" xml:space="preserve">'
                f"{render_spans(spans)}{appear(t)}</text>"
            )
            t += delay
            continue

        # Prompt line ("cmd" or final "idle").
        body.append(
            f'<text x="{PAD_X}" y="{y}" opacity="0" xml:space="preserve">'
            f"{render_spans(PROMPT)}{appear(t)}</text>"
        )
        cursor_y = y - FONT_SIZE + 2

        if kind == "idle":
            t += POST_TYPE
            body.append(
                f'<rect x="{cmd_x:.1f}" y="{cursor_y}" width="{CHAR_W:.1f}" height="{FONT_SIZE + 3}" '
                f'fill="{TEXT}" opacity="0">'
                f'<animate attributeName="opacity" values="0.85;0" calcMode="discrete" dur="1.1s" '
                f'begin="{fmt(t)}" repeatCount="indefinite"/></rect>'
            )
            continue

        command = step[1]
        n = len(command)
        type_start = t + PRE_TYPE
        type_dur = (n + 1) * PER_CHAR
        key_times = ";".join(f"{i / (n + 1):.4f}" for i in range(n + 1))
        widths = [i * CHAR_W for i in range(n)] + [n * CHAR_W + 6]
        width_values = ";".join(f"{w:.1f}" for w in widths)
        x_values = ";".join(f"{cmd_x + i * CHAR_W:.1f}" for i in range(n + 1))
        clip_id = f"type{index}"

        defs.append(
            f'<clipPath id="{clip_id}"><rect x="{cmd_x:.1f}" y="{cursor_y - 4}" width="0" height="{LINE_H}">'
            f'<animate attributeName="width" values="{width_values}" keyTimes="{key_times}" '
            f'calcMode="discrete" begin="{fmt(type_start)}" dur="{fmt(type_dur)}" fill="freeze"/>'
            f"</rect></clipPath>"
        )
        body.append(
            f'<text x="{cmd_x:.1f}" y="{y}" fill="{TEXT}" clip-path="url(#{clip_id})" xml:space="preserve">'
            f"{escape(command)}</text>"
        )
        done = type_start + type_dur
        body.append(
            f'<rect x="{cmd_x:.1f}" y="{cursor_y}" width="{CHAR_W:.1f}" height="{FONT_SIZE + 3}" '
            f'fill="{TEXT}" opacity="0">'
            f"{appear(t)}"
            f'<set attributeName="opacity" to="0" begin="{fmt(done + POST_TYPE)}" fill="freeze"/>'
            f'<animate attributeName="x" values="{x_values}" keyTimes="{key_times}" calcMode="discrete" '
            f'begin="{fmt(type_start)}" dur="{fmt(type_dur)}" fill="freeze"/></rect>'
        )
        t = done + POST_TYPE

    height = FIRST_BASELINE + (len(SCRIPT) - 1) * LINE_H + BOTTOM_PAD
    title = "analyst@ir-lab: ~ — zsh"

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{height}" viewBox="0 0 {WIDTH} {height}" role="img" aria-labelledby="t d">
<title id="t">Alvaro Ruiz Cordoba — Cybersecurity Engineer</title>
<desc id="d">Animated terminal: whoami prints Alvaro Ruiz Cordoba, Cybersecurity Engineer, Monitoring and Incident Response. Focus: incident response and forensics, threat hunting and detection, malware analysis, automation and hardening.</desc>
<defs>
<pattern id="scan" width="4" height="3" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="#ffffff" opacity="0.025"/></pattern>
{chr(10).join(defs)}
</defs>
<rect x="0.5" y="0.5" width="{WIDTH - 1}" height="{height - 1}" rx="10" fill="{BG}" stroke="{BORDER}"/>
<path d="M0.5 {TITLE_H} V10.5 a10 10 0 0 1 10 -10 H{WIDTH - 10.5} a10 10 0 0 1 10 10 V{TITLE_H} Z" fill="{BAR}"/>
<line x1="0.5" y1="{TITLE_H}" x2="{WIDTH - 0.5}" y2="{TITLE_H}" stroke="{BORDER}"/>
<circle cx="22" cy="{TITLE_H / 2}" r="6" fill="#ff5f56"/>
<circle cx="42" cy="{TITLE_H / 2}" r="6" fill="#ffbd2e"/>
<circle cx="62" cy="{TITLE_H / 2}" r="6" fill="#27c93f"/>
<text x="{WIDTH / 2}" y="{TITLE_H / 2 + 4.5}" fill="{MUTED}" font-family="{FONT}" font-size="13" text-anchor="middle">{escape(title)}</text>
<g font-family="{FONT}" font-size="{FONT_SIZE}">
{chr(10).join(body)}
</g>
<rect x="1" y="{TITLE_H + 1}" width="{WIDTH - 2}" height="{height - TITLE_H - 2}" rx="9" fill="url(#scan)" pointer-events="none"/>
</svg>
"""


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else root / "assets" / "terminal.svg"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(build(), encoding="utf-8")
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
