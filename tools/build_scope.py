"""Build assets/scope-dark.svg and assets/scope-light.svg (1180x380)."""

from __future__ import annotations

import json
from pathlib import Path
from svg_common import ASSETS_DIR, DATA_DIR, FONT_STACK, THEMES, esc, load_profile


def _load_contrib() -> tuple[dict, bool]:
    """Load contrib.json if present, else sample-contrib.json. Return (data, is_sample)."""
    live_path = DATA_DIR / "contrib.json"
    sample_path = DATA_DIR / "sample-contrib.json"
    if live_path.exists():
        data = json.loads(live_path.read_text(encoding="utf-8"))
        return data, bool(data.get("is_sample", False))
    data = json.loads(sample_path.read_text(encoding="utf-8"))
    return data, True


def _compute_stats(weeks: list[dict]) -> tuple[int, int, int, list[int]]:
    """Compute (total, peak_week, longest_streak, weekly_totals) from 52 weeks."""
    weekly_totals: list[int] = []
    total = 0
    longest = 0
    current = 0
    for w in weeks:
        days = w.get("days", [])
        w_sum = sum(int(d.get("count", 0)) for d in days)
        weekly_totals.append(w_sum)
        total += w_sum
        for d in days:
            if int(d.get("count", 0)) > 0:
                current += 1
                if current > longest:
                    longest = current
            else:
                current = 0
    peak_week = max(weekly_totals) if weekly_totals else 0
    return total, peak_week, longest, weekly_totals


def render_scope(theme: str, profile: dict, contrib: dict, is_sample: bool) -> str:
    """Render oscilloscope + logic analyzer commit map SVG."""
    t = THEMES[theme]
    accent = t["accent_cyan"] if theme == "dark" else t["accent_blue"]
    weeks = contrib.get("weeks", [])[-52:]
    total, peak_week, longest_streak, weekly_totals = _compute_stats(weeks)
    total = int(contrib["total"]) if "total" in contrib else total
    max_w = max(peak_week, 1)

    sx, sy, sw, sh = 24, 46, 984, 134  # Analog scope screen
    lx, ly, lw, lh = 24, 192, 984, 108  # Logic analyzer screen

    aria = (
        f"{profile['name']} — Oscilloscope commit history: {total} total contributions, "
        f"peak week {peak_week}, longest streak {longest_streak} days."
    )

    parts: list[str] = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" width="1180" height="356" viewBox="0 0 1180 356" '
        f'role="img" aria-label="{esc(aria)}">',
        f"<title>{esc(profile['name'])} — Oscilloscope Commit Map</title>",
        "<defs>",
        f'<linearGradient id="scope-bg" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0%" stop-color="{t["bg0"]}"/>'
        f'<stop offset="100%" stop-color="{t["bg2"]}"/>'
        f"</linearGradient>",
        f'<filter id="trace-glow" x="-10%" y="-20%" width="120%" height="140%">'
        f'<feGaussianBlur stdDeviation="2.2" result="blur"/>'
        f'<feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>'
        f"</filter>",
        "</defs>",
        # Outer bezel (black gradient + visible border)
        f'<rect width="1180" height="356" rx="20" fill="url(#scope-bg)" stroke="{t["bezel_border"]}" stroke-width="1.4"/>',
        # Header bar
        f'<text x="28" y="32" font-family="{FONT_STACK}" font-size="14" font-weight="700" '
        f'fill="{t["scope_trace"]}">CH1 ACTIVITY</text>',
        f'<text x="178" y="32" font-family="{FONT_STACK}" font-size="12.5" '
        f'fill="{t["text_muted"]}">TIME 1W/div   TRIG ▲</text>',
        f'<text x="1008" y="32" text-anchor="end" font-family="{FONT_STACK}" font-size="12.5" '
        f'font-weight="700" fill="{t["accent_green"]}">[ RUN ]</text>',
        # Analog screen
        f'<rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" rx="8" fill="{t["scope_screen"]}" '
        f'stroke="{t["panel_border"]}" stroke-width="1.2"/>',
    ]

    # 10x8 graticule + dotted minor ticks
    parts.append('<g id="graticule">')
    for col in range(1, 10):
        gx = sx + (sw * col) / 10
        parts.append(
            f'<line x1="{gx:.1f}" y1="{sy}" x2="{gx:.1f}" y2="{sy + sh}" '
            f'stroke="{t["scope_grid"]}" stroke-width="0.9"/>'
        )
    for row in range(1, 8):
        gy = sy + (sh * row) / 8
        parts.append(
            f'<line x1="{sx}" y1="{gy:.1f}" x2="{sx + sw}" y2="{gy:.1f}" '
            f'stroke="{t["scope_grid"]}" stroke-width="0.9"/>'
        )
    # Center crosshairs with dotted minor ticks
    parts.append(
        f'<line x1="{sx}" y1="{sy + sh / 2}" x2="{sx + sw}" y2="{sy + sh / 2}" '
        f'stroke="{t["scope_grid"]}" stroke-width="1.2" stroke-dasharray="2 4"/>'
    )
    parts.append(
        f'<line x1="{sx + sw / 2}" y1="{sy}" x2="{sx + sw / 2}" y2="{sy + sh}" '
        f'stroke="{t["scope_grid"]}" stroke-width="1.2" stroke-dasharray="2 4"/>'
    )
    parts.append("</g>")

    # Decorative REF CLK square wave (clearly labeled)
    ref_y = sy + 24
    ref_pts: list[str] = []
    for k in range(26):
        rx = sx + 12 + k * 37
        y_hi = ref_y - 6
        y_lo = ref_y + 6
        ref_pts.append(f"{rx},{y_lo} {rx},{y_hi} {rx + 18},{y_hi} {rx + 18},{y_lo}")
    parts.append(
        f'<path d="M {" L ".join(ref_pts)}" fill="none" stroke="{t["scope_ref"]}" '
        f'stroke-width="1" opacity="0.32"/>'
    )
    parts.append(
        f'<text x="{sx + 10}" y="{sy + 16}" font-family="{FONT_STACK}" font-size="12" '
        f'fill="{t["scope_ref"]}" opacity="0.8">REF CLK</text>'
    )

    # Analog CH1 commit trace (52 weeks)
    n_weeks = max(len(weekly_totals), 1)
    dx = (sw - 24) / max(n_weeks - 1, 1)
    trace_pts: list[str] = []
    for idx, val in enumerate(weekly_totals):
        px = sx + 12 + idx * dx
        py = sy + sh - 16 - (val / max_w) * (sh - 44)
        trace_pts.append(f"{px:.1f},{py:.1f}")
    trace_d = "M " + " L ".join(trace_pts)
    parts.append(
        f'<path d="{trace_d}" fill="none" stroke="{t["scope_trace"]}" stroke-width="2.2" '
        f'stroke-linecap="round" stroke-linejoin="round" '
        + ('filter="url(#trace-glow)"' if theme == "dark" else "")
        + "/>"
    )

    # Blinking trigger marker at peak week
    if weekly_totals:
        peak_idx = weekly_totals.index(peak_week)
        trig_x = sx + 12 + peak_idx * dx
        parts.append(
            f'<polygon points="{trig_x:.1f},{sy + 6} {trig_x - 5:.1f},{sy + 15} {trig_x + 5:.1f},{sy + 15}" '
            f'fill="{t["accent_amber"]}">'
            f'<animate attributeName="opacity" values="1;0.25;1" dur="1.6s" repeatCount="indefinite"/>'
            f"</polygon>"
        )

    # Slow sweep line across screen
    parts.append(
        f'<line x1="{sx}" y1="{sy}" x2="{sx}" y2="{sy + sh}" stroke="{t["scope_trace"]}" '
        f'stroke-width="1.2" opacity="0.35">'
        f'<animate attributeName="x1" from="{sx}" to="{sx + sw}" dur="7.5s" repeatCount="indefinite"/>'
        f'<animate attributeName="x2" from="{sx}" to="{sx + sw}" dur="7.5s" repeatCount="indefinite"/>'
        f"</line>"
    )

    # SAMPLE DATA stamp if using sample-contrib.json
    if is_sample:
        parts.append(
            f'<g opacity="0.88">'
            f'<rect x="{sx + sw - 134}" y="{sy + 10}" width="122" height="22" rx="4" '
            f'fill="{t["bg1"]}" stroke="{t["accent_amber"]}" stroke-width="1.2"/>'
            f'<text x="{sx + sw - 73}" y="{sy + 25}" text-anchor="middle" font-family="{FONT_STACK}" '
            f'font-size="12" font-weight="700" fill="{t["accent_amber"]}">SAMPLE DATA</text>'
            f"</g>"
        )

    # Logic Analyzer panel (7 rows SUN..SAT x 52 columns)
    parts.append(
        f'<rect x="{lx}" y="{ly}" width="{lw}" height="{lh}" rx="8" fill="{t["scope_screen"]}" '
        f'stroke="{t["panel_border"]}" stroke-width="1.2"/>'
    )
    day_names = ["SUN", "MON", "TUE", "WED", "THU", "FRI", "SAT"]
    cell_x0 = lx + 48
    cell_w = (lw - 60) / 52
    row_h = (lh - 16) / 7
    for r in range(7):
        ry = ly + 10 + r * row_h
        parts.append(
            f'<text x="{lx + 10}" y="{ry + 11:.1f}" font-family="{FONT_STACK}" font-size="12" '
            f'fill="{t["text_muted"]}">{day_names[r]}</text>'
        )
        # Baseline
        parts.append(
            f'<line x1="{cell_x0}" y1="{ry + row_h - 3:.1f}" x2="{lx + lw - 12}" y2="{ry + row_h - 3:.1f}" '
            f'stroke="{t["scope_logic_dim"]}" stroke-width="1"/>'
        )
        for c, w in enumerate(weeks):
            days = w.get("days", [])
            count = int(days[r].get("count", 0)) if r < len(days) else 0
            cx = cell_x0 + c * cell_w
            if count > 0:
                shade = "0.95" if count >= 4 else "0.50"
                parts.append(
                    f'<rect x="{cx + 1:.1f}" y="{ry + 2:.1f}" width="{max(cell_w - 2.5, 4):.1f}" '
                    f'height="{row_h - 6:.1f}" rx="1.5" fill="{t["scope_logic"]}" '
                    f'fill-opacity="{shade}"/>'
                )

    # Right-side Scope Bezel Knobs & Buttons (evenly distributed across y=46..300)
    kx = 1090
    parts.append(
        f'<rect x="1024" y="46" width="132" height="254" rx="10" fill="{t["panel"]}" '
        f'fill-opacity="{t["panel_opacity"]}" stroke="{t["panel_border"]}" stroke-width="1.1"/>'
    )
    for ky, lbl in ((82, "VOLTS/DIV"), (144, "TIME/DIV"), (206, "TRIG LVL")):
        parts.append(f'<circle cx="{kx}" cy="{ky}" r="16" fill="{t["chip_body"]}" stroke="{t["panel_border"]}" stroke-width="1.3"/>')
        parts.append(f'<line x1="{kx}" y1="{ky}" x2="{kx + 8}" y2="{ky - 10}" stroke="{accent}" stroke-width="2" stroke-linecap="round"/>')
        parts.append(
            f'<text x="{kx}" y="{ky + 29}" text-anchor="middle" font-family="{FONT_STACK}" '
            f'font-size="12" fill="{t["text_muted"]}">{lbl}</text>'
        )
    parts.append(
        f'<rect x="1040" y="262" width="46" height="22" rx="4" fill="{t["pill_bg"]}" stroke="{t["accent_green"]}" stroke-width="1"/>'
        f'<text x="1063" y="277" text-anchor="middle" font-family="{FONT_STACK}" font-size="12" fill="{t["accent_green"]}">AUTO</text>'
    )
    parts.append(
        f'<rect x="1094" y="262" width="46" height="22" rx="4" fill="{t["pill_bg"]}" stroke="{t["panel_border"]}" stroke-width="1"/>'
        f'<text x="1117" y="277" text-anchor="middle" font-family="{FONT_STACK}" font-size="12" fill="{t["text_secondary"]}">HOLD</text>'
    )

    # Footer readout
    parts.append(
        f'<text x="28" y="332" font-family="{FONT_STACK}" font-size="14" font-weight="600" fill="{t["text_primary"]}">'
        f'TOTAL: <tspan fill="{t["scope_trace"]}">{total}</tspan>   ·   '
        f'PEAK WEEK: <tspan fill="{accent}">{peak_week}</tspan>   ·   '
        f'LONGEST STREAK: <tspan fill="{t["accent_amber"]}">{longest_streak}d</tspan></text>'
    )
    parts.append(
        f'<text x="1152" y="332" text-anchor="end" font-family="{FONT_STACK}" font-size="12.5" '
        f'fill="{t["text_muted"]}">LOGIC CH0–CH6 (SUN–SAT) · 52W</text>'
    )
    parts.append("</svg>")
    return "\n".join(parts)


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    profile = load_profile()
    contrib, is_sample = _load_contrib()
    for theme in ("dark", "light"):
        out = ASSETS_DIR / f"scope-{theme}.svg"
        out.write_text(render_scope(theme, profile, contrib, is_sample), encoding="utf-8")
        print(f"Wrote {out} ({out.stat().st_size} bytes, is_sample={is_sample})")


if __name__ == "__main__":
    main()
