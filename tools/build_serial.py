"""Build 1180x240 assets/serial-dark.svg and assets/serial-light.svg from data/stats.json."""

from __future__ import annotations

import json
import re
import sys
import time

from svg_common import ASSETS_DIR, DATA_DIR, FONT_STACK, ROOT_DIR, THEMES, esc, load_profile

MONO_STACK = "ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace"


def _load_stats() -> dict:
    stats_path = DATA_DIR / "stats.json"
    if not stats_path.exists():
        raise FileNotFoundError(f"Missing {stats_path}; run tools/fetch_stats.py first.")
    return json.loads(stats_path.read_text(encoding="utf-8"))


def render_serial(theme: str, profile: dict, stats: dict) -> str:
    """Render 1180x240 Serial Monitor card displaying real GitHub stats and streaks."""
    t = THEMES[theme]
    accent = t["accent_cyan"] if theme == "dark" else t["accent_blue"]

    aria = (
        f"{profile['name']} — Serial Monitor GitHub stats: "
        f"{stats['total_contributions']} contributions, "
        f"{stats['current_streak']}d current streak, "
        f"{stats['longest_streak']}d longest streak, "
        f"{stats['stars']} stars, {stats['repos']} repos."
    )

    rows = [
        ("STARS_EARNED", str(stats["stars"])),
        ("COMMITS_52W", str(stats["commits"])),
        ("PULL_REQUESTS", str(stats["prs"])),
        ("ISSUES_OPENED", str(stats["issues"])),
        ("REPOS_OWNED", str(stats["repos"])),
    ]

    streaks = [
        ("TOTAL CONTRIB", str(stats["total_contributions"]), "52W WINDOW", t["text_primary"]),
        ("CURRENT STREAK", f"{stats['current_streak']}d", "ACTIVE RUN", accent),
        ("LONGEST STREAK", f"{stats['longest_streak']}d", "PEAK RECORD", t["accent_green"]),
    ]

    parts: list[str] = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" width="1180" height="240" viewBox="0 0 1180 240" '
        f'role="img" aria-label="{esc(aria)}">',
        f"<title>{esc(profile['name'])} — Serial Monitor GitHub Stats</title>",
        "<defs>",
        f'<linearGradient id="ser-bg" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0%" stop-color="{t["bg0"]}"/>'
        f'<stop offset="100%" stop-color="{t["bg2"]}"/>'
        f"</linearGradient>",
        "</defs>",
        f'<rect width="1180" height="240" rx="20" fill="url(#ser-bg)" stroke="{t["bezel_border"]}" stroke-width="1.4"/>',
        # Serial Monitor header bar
        f'<text x="32" y="34" font-family="{MONO_STACK}" font-size="13.5" font-weight="700" '
        f'letter-spacing="1.2" fill="{t["text_primary"]}">SERIAL.MONITOR</text>',
        f'<text x="184" y="34" font-family="{MONO_STACK}" font-size="12.5" '
        f'fill="{t["text_muted"]}">115200 baud  ·  /dev/ttyUSB0</text>',
        f'<circle cx="1076" cy="29" r="3.5" fill="{t["accent_green"]}">'
        f'<animate attributeName="opacity" values="1;0.35;1" dur="2.8s" repeatCount="indefinite"/></circle>',
        f'<text x="1148" y="34" text-anchor="end" font-family="{MONO_STACK}" font-size="12.5" '
        f'font-weight="700" fill="{t["accent_green"]}">RX LIVE</text>',
        f'<line x1="28" y1="48" x2="1152" y2="48" stroke="{t["panel_border"]}" stroke-width="1" opacity="0.75"/>',
        # Vertical divider between STATS.RX and STREAK.TELEMETRY
        f'<line x1="560" y1="62" x2="560" y2="218" stroke="{t["panel_border"]}" stroke-width="1" opacity="0.75"/>',
        # Left column: STATS.RX
        f'<text x="32" y="76" font-family="{FONT_STACK}" font-size="12.5" font-weight="600" '
        f'letter-spacing="1.4" fill="{accent}">STATS.RX</text>',
    ]

    ry = 104
    for key, val in rows:
        parts.append(
            f'<text x="32" y="{ry}" font-family="{MONO_STACK}" font-size="13.5" '
            f'fill="{t["text_muted"]}">&gt; {key}</text>'
        )
        parts.append(
            f'<text x="524" y="{ry}" text-anchor="end" font-family="{MONO_STACK}" font-size="15" '
            f'font-weight="700" fill="{t["text_primary"]}">{esc(val)}</text>'
        )
        ry += 27

    # Right column: STREAK.TELEMETRY
    parts.append(
        f'<text x="592" y="76" font-family="{FONT_STACK}" font-size="12.5" font-weight="600" '
        f'letter-spacing="1.4" fill="{accent}">STREAK.TELEMETRY</text>'
    )

    col_centers = [682, 870, 1058]
    for idx, (label, big_val, sub, col) in enumerate(streaks):
        cx = col_centers[idx]
        if idx > 0:
            vx = cx - 94
            parts.append(
                f'<line x1="{vx}" y1="98" x2="{vx}" y2="206" stroke="{t["panel_border"]}" stroke-width="1" opacity="0.6"/>'
            )
        parts.append(
            f'<text x="{cx}" y="114" text-anchor="middle" font-family="{MONO_STACK}" font-size="12" '
            f'font-weight="600" letter-spacing="1" fill="{t["text_muted"]}">{label}</text>'
        )
        parts.append(
            f'<text x="{cx}" y="164" text-anchor="middle" font-family="{FONT_STACK}" font-size="38" '
            f'font-weight="700" fill="{col}">{esc(big_val)}</text>'
        )
        parts.append(
            f'<text x="{cx}" y="196" text-anchor="middle" font-family="{MONO_STACK}" font-size="12" '
            f'fill="{t["text_muted"]}">{sub}</text>'
        )

    parts.append("</svg>")
    return "\n".join(parts)


def bump_readme_cache() -> None:
    """Update the serial SVG cache-busting query string in README.md."""
    readme = ROOT_DIR / "README.md"
    text = readme.read_text(encoding="utf-8")
    ts = int(time.time())
    updated = re.sub(
        r"(assets/serial-(?:dark|light)\.svg)(?:\?v=\d+)?",
        rf"\1?v={ts}",
        text,
    )
    if updated != text:
        readme.write_text(updated, encoding="utf-8")
        print(f"Updated {readme} serial SVG cache buster to v={ts}")


def main() -> None:
    if "--bump-readme" in sys.argv[1:]:
        bump_readme_cache()
        return
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    profile = load_profile()
    stats = _load_stats()
    for theme in ("dark", "light"):
        out = ASSETS_DIR / f"serial-{theme}.svg"
        out.write_text(render_serial(theme, profile, stats), encoding="utf-8")
        print(f"Wrote {out} ({out.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
