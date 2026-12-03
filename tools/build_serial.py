"""Build 1180x248 IoT LCD Serial Monitor SVGs (assets/serial-dark.svg & assets/serial-light.svg)."""

from __future__ import annotations

import json

from svg_common import ASSETS_DIR, DATA_DIR, THEMES, esc, load_profile

MONO_STACK = "ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace"


def _load_stats() -> dict:
    stats_path = DATA_DIR / "stats.json"
    if not stats_path.exists():
        raise FileNotFoundError(f"Missing {stats_path}; run tools/fetch_stats.py first.")
    return json.loads(stats_path.read_text(encoding="utf-8"))


def render_serial(theme: str, profile: dict, stats: dict) -> str:
    """Render 1180x248 IoT I2C LCD module displaying real-time GitHub stats and streaks."""
    t = THEMES[theme]
    accent = t["accent_cyan"] if theme == "dark" else t["accent_blue"]
    lcd_bg = "#041814" if theme == "dark" else "#E6F7F2"
    lcd_border = "#0F3D34" if theme == "dark" else "#99F6E4"
    lcd_fg = "#34D399" if theme == "dark" else "#064E3B"
    lcd_hi = "#22D3EE" if theme == "dark" else "#0E7490"
    lcd_dim = "#6EE7B7" if theme == "dark" else "#047857"
    bezel_fill = "#0B0F17" if theme == "dark" else "#E2E8F0"

    aria = (
        f"{profile['name']} — IoT LCD Serial Monitor GitHub stats: "
        f"{stats['total_contributions']} contributions, "
        f"{stats['current_streak']}d current streak, "
        f"{stats['longest_streak']}d longest streak, "
        f"{stats['stars']} stars, {stats['repos']} repos."
    )

    parts: list[str] = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" width="1180" height="248" viewBox="0 0 1180 248" '
        f'role="img" aria-label="{esc(aria)}">',
        f"<title>{esc(profile['name'])} — IoT LCD Serial Monitor</title>",
        "<defs>",
        f'<linearGradient id="pcb-bg" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0%" stop-color="{t["bg0"]}"/>'
        f'<stop offset="100%" stop-color="{t["bg2"]}"/>'
        f"</linearGradient>",
        f'<pattern id="lcd-matrix" width="14" height="18" patternUnits="userSpaceOnUse">'
        f'<rect x="1" y="1" width="11" height="15" rx="1" fill="none" stroke="{lcd_fg}" '
        f'stroke-opacity="0.06" stroke-width="0.6"/>'
        f"</pattern>",
        "</defs>",
        # Outer PCB board
        f'<rect width="1180" height="248" rx="18" fill="url(#pcb-bg)" stroke="{t["bezel_border"]}" stroke-width="1.4"/>',
    ]

    # 4 corner PCB mounting holes
    for hx, hy in ((26, 26), (1154, 26), (26, 222), (1154, 222)):
        parts.append(f'<circle cx="{hx}" cy="{hy}" r="8" fill="none" stroke="{t["accent_amber"]}" stroke-width="2"/>')
        parts.append(f'<circle cx="{hx}" cy="{hy}" r="4.2" fill="{t["bg0"]}"/>')

    # Top 16-pin LCD header solder pads
    for i in range(16):
        px = 148 + i * 24
        parts.append(f'<circle cx="{px}" cy="19" r="4.5" fill="none" stroke="{t["accent_amber"]}" stroke-width="1.6"/>')
        parts.append(f'<circle cx="{px}" cy="19" r="1.8" fill="{t["text_muted"]}"/>')

    # Top-right I2C backpack silkscreen label + blinking RX LED
    parts.append(
        f'<text x="1084" y="24" text-anchor="end" font-family="{MONO_STACK}" font-size="12" '
        f'font-weight="600" fill="{t["text_muted"]}">I2C · ADDR 0x27 · 115200</text>'
    )
    parts.append(
        f'<circle cx="1104" cy="20" r="3.5" fill="{t["accent_green"]}">'
        f'<animate attributeName="opacity" values="1;0.3;1" dur="2.2s" repeatCount="indefinite"/></circle>'
    )

    # Metallic/matte LCD bezel
    parts.append(
        f'<rect x="52" y="36" width="1076" height="178" rx="10" fill="{bezel_fill}" '
        f'stroke="{t["panel_border"]}" stroke-width="1.4"/>'
    )
    # Backlit LCD display glass
    parts.append(
        f'<rect x="70" y="50" width="1040" height="150" rx="6" fill="{lcd_bg}" '
        f'stroke="{lcd_border}" stroke-width="1.2"/>'
    )
    parts.append('<rect x="70" y="50" width="1040" height="150" rx="6" fill="url(#lcd-matrix)"/>')

    # LCD Screen Top Line
    parts.append(
        f'<text x="92" y="74" font-family="{MONO_STACK}" font-size="13" font-weight="700" '
        f'fill="{lcd_hi}">&gt; LCD_SERIAL_MON :: {esc(stats["username"].upper())}</text>'
    )
    parts.append(
        f'<text x="1088" y="74" text-anchor="end" font-family="{MONO_STACK}" font-size="12.5" '
        f'font-weight="700" fill="{lcd_fg}">[ RX LIVE ]</text>'
    )
    parts.append(f'<line x1="92" y1="84" x2="1088" y2="84" stroke="{lcd_fg}" stroke-opacity="0.25" stroke-width="1"/>')

    # Left LCD section: GitHub Stats (2-row / clean key-value lines)
    left_rows = [
        ("STARS", str(stats["stars"]), "COMMITS", str(stats["commits"])),
        ("PRS", str(stats["prs"]), "ISSUES", str(stats["issues"])),
        ("REPOS", str(stats["repos"]), "SYNC", "REAL-TIME"),
    ]
    ry = 114
    for k1, v1, k2, v2 in left_rows:
        parts.append(
            f'<text x="92" y="{ry}" font-family="{MONO_STACK}" font-size="14.5" fill="{lcd_dim}">'
            f'{k1:<8}<tspan font-weight="700" fill="{lcd_fg}">{esc(v1)}</tspan></text>'
        )
        parts.append(
            f'<text x="316" y="{ry}" font-family="{MONO_STACK}" font-size="14.5" fill="{lcd_dim}">'
            f'{k2:<8}<tspan font-weight="700" fill="{lcd_fg}">{esc(v2)}</tspan></text>'
        )
        ry += 32

    # Center LCD divider
    parts.append(f'<line x1="560" y1="96" x2="560" y2="188" stroke="{lcd_fg}" stroke-opacity="0.28" stroke-width="1"/>')

    # Right LCD section: 3 Streak Telemetry Blocks
    streaks = [
        ("TOTAL", str(stats["total_contributions"]), "52W CONTRIB", lcd_fg),
        ("CURRENT", f"{stats['current_streak']}d", "STREAK", lcd_hi),
        ("LONGEST", f"{stats['longest_streak']}d", "RECORD", lcd_fg),
    ]
    centers = [650, 826, 1002]
    for idx, (lbl, val, sub, col) in enumerate(streaks):
        cx = centers[idx]
        if idx > 0:
            parts.append(
                f'<line x1="{cx - 88}" y1="100" x2="{cx - 88}" y2="184" '
                f'stroke="{lcd_fg}" stroke-opacity="0.2" stroke-width="1"/>'
            )
        parts.append(
            f'<text x="{cx}" y="114" text-anchor="middle" font-family="{MONO_STACK}" font-size="12" '
            f'font-weight="700" letter-spacing="1" fill="{lcd_dim}">{lbl}</text>'
        )
        parts.append(
            f'<text x="{cx}" y="158" text-anchor="middle" font-family="{MONO_STACK}" font-size="34" '
            f'font-weight="700" fill="{col}">{esc(val)}</text>'
        )
        parts.append(
            f'<text x="{cx}" y="182" text-anchor="middle" font-family="{MONO_STACK}" font-size="11.5" '
            f'fill="{lcd_dim}">{sub}</text>'
        )

    # Bottom PCB silkscreen
    parts.append(
        f'<text x="590" y="234" text-anchor="middle" font-family="{MONO_STACK}" font-size="12" '
        f'fill="{t["text_muted"]}">IOT CHARACTER LCD MODULE · PCF8574 I2C · LIVE GITHUB TELEMETRY</text>'
    )
    parts.append("</svg>")
    return "\n".join(parts)


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    profile = load_profile()
    stats = _load_stats()
    for theme in ("dark", "light"):
        out = ASSETS_DIR / f"serial-{theme}.svg"
        out.write_text(render_serial(theme, profile, stats), encoding="utf-8")
        print(f"Wrote {out} ({out.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
