"""Build minimalist 1180x280 assets/scope-dark.svg and assets/scope-light.svg."""

from __future__ import annotations

import json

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
    """Render minimalist 1180x280 oscilloscope + logic dot-grid commit map."""
    t = THEMES[theme]
    accent = t["accent_cyan"] if theme == "dark" else t["accent_blue"]
    weeks = contrib.get("weeks", [])[-52:]
    total, peak_week, longest_streak, weekly_totals = _compute_stats(weeks)
    total = int(contrib["total"]) if "total" in contrib else total
    max_w = max(peak_week, 1)

    sx, sy, sw, sh = 28, 48, 1124, 112  # Full-width analog screen
    ly, lh = 172, 64                    # Compact 7-row dot-grid strip

    aria = (
        f"{profile['name']} — Oscilloscope commit history: {total} total contributions, "
        f"peak week {peak_week}, longest streak {longest_streak} days."
    )

    parts: list[str] = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" width="1180" height="280" viewBox="0 0 1180 280" '
        f'role="img" aria-label="{esc(aria)}">',
        f"<title>{esc(profile['name'])} — Oscilloscope Commit Map</title>",
        "<defs>",
        f'<linearGradient id="scope-bg" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0%" stop-color="{t["bg0"]}"/>'
        f'<stop offset="100%" stop-color="{t["bg2"]}"/>'
        f"</linearGradient>",
        "</defs>",
        # Outer frame matching profile cards
        f'<rect width="1180" height="280" rx="20" fill="url(#scope-bg)" stroke="{t["bezel_border"]}" stroke-width="1.4"/>',
        # Minimalist header bar
        f'<text x="28" y="32" font-family="{FONT_STACK}" font-size="14" font-weight="700" '
        f'fill="{t["scope_trace"]}">CH1 ACTIVITY</text>',
        f'<text x="164" y="32" font-family="{FONT_STACK}" font-size="12.5" '
        f'fill="{t["text_muted"]}">1W/div   TRIG ▲</text>',
    ]
    if is_sample:
        parts.append(
            f'<text x="1080" y="32" text-anchor="end" font-family="{FONT_STACK}" font-size="12" '
            f'font-weight="600" fill="{t["accent_amber"]}">SAMPLE DATA</text>'
        )
    parts.append(
        f'<text x="1152" y="32" text-anchor="end" font-family="{FONT_STACK}" font-size="12.5" '
        f'font-weight="600" fill="{t["accent_green"]}">RUN</text>'
    )

    # Subtle 10x6 graticule (no heavy border)
    parts.append('<g id="graticule">')
    parts.append(
        f'<rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" rx="8" fill="{t["scope_screen"]}" '
        f'stroke="{t["panel_border"]}" stroke-width="1"/>'
    )
    for col in range(1, 10):
        gx = sx + (sw * col) / 10
        parts.append(
            f'<line x1="{gx:.1f}" y1="{sy}" x2="{gx:.1f}" y2="{sy + sh}" '
            f'stroke="{t["scope_grid"]}" stroke-width="0.8" stroke-opacity="0.45"/>'
        )
    for row in range(1, 6):
        gy = sy + (sh * row) / 6
        parts.append(
            f'<line x1="{sx}" y1="{gy:.1f}" x2="{sx + sw}" y2="{gy:.1f}" '
            f'stroke="{t["scope_grid"]}" stroke-width="0.8" stroke-opacity="0.45"/>'
        )
    parts.append("</g>")

    # Crisp 1.8px CH1 trace (no glow filter)
    n_weeks = max(len(weekly_totals), 1)
    dx = (sw - 24) / max(n_weeks - 1, 1)
    trace_pts: list[str] = []
    for idx, val in enumerate(weekly_totals):
        px = sx + 12 + idx * dx
        py = sy + sh - 14 - (val / max_w) * (sh - 30)
        trace_pts.append(f"{px:.1f},{py:.1f}")
    parts.append(
        f'<path d="M {" L ".join(trace_pts)}" fill="none" stroke="{t["scope_trace"]}" stroke-width="1.8" '
        f'stroke-linecap="round" stroke-linejoin="round"/>'
    )

    # Tiny trigger marker at peak week
    if weekly_totals:
        peak_idx = weekly_totals.index(peak_week)
        trig_x = sx + 12 + peak_idx * dx
        parts.append(
            f'<polygon points="{trig_x:.1f},{sy + 5} {trig_x - 4:.1f},{sy + 12} {trig_x + 4:.1f},{sy + 12}" '
            f'fill="{t["accent_amber"]}"/>'
        )

    # Slow 10s sweep line
    parts.append(
        f'<line x1="{sx}" y1="{sy}" x2="{sx}" y2="{sy + sh}" stroke="{t["scope_trace"]}" '
        f'stroke-width="1" opacity="0.3">'
        f'<animate attributeName="x1" from="{sx}" to="{sx + sw}" dur="10s" repeatCount="indefinite"/>'
        f'<animate attributeName="x2" from="{sx}" to="{sx + sw}" dur="10s" repeatCount="indefinite"/>'
        f"</line>"
    )

    # Minimalist 7-row x 52-col logic dot strip
    day_names = ["SUN", "MON", "TUE", "WED", "THU", "FRI", "SAT"]
    cell_x0 = sx + 52
    dot_dx = (sw - 68) / 51
    row_h = lh / 7
    parts.append('<g id="logic-dots">')
    for r in range(7):
        cy = ly + 5 + r * row_h
        if r in (0, 3, 6):
            parts.append(
                f'<text x="{sx + 4}" y="{cy + 4:.1f}" font-family="{FONT_STACK}" font-size="11" '
                f'fill="{t["text_muted"]}">{day_names[r]}</text>'
            )
        for c, w in enumerate(weeks):
            days = w.get("days", [])
            count = int(days[r].get("count", 0)) if r < len(days) else 0
            cx = cell_x0 + c * dot_dx
            if count > 0:
                shade = "0.95" if count >= 4 else "0.50"
                parts.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="2.3" fill="{t["scope_logic"]}" fill-opacity="{shade}"/>')
            else:
                parts.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="1.6" fill="{t["panel_border"]}" fill-opacity="0.45"/>')
    parts.append("</g>")

    # Quiet footer readout
    parts.append(
        f'<text x="28" y="260" font-family="{FONT_STACK}" font-size="14" font-weight="600" fill="{t["text_primary"]}">'
        f'TOTAL: <tspan fill="{t["scope_trace"]}">{total}</tspan>   ·   '
        f'PEAK WEEK: <tspan fill="{accent}">{peak_week}</tspan>   ·   '
        f'LONGEST STREAK: <tspan fill="{t["accent_amber"]}">{longest_streak}d</tspan></text>'
    )
    parts.append(
        f'<text x="1152" y="260" text-anchor="end" font-family="{FONT_STACK}" font-size="12.5" '
        f'fill="{t["text_muted"]}">LOGIC CH0–CH6 · 52W</text>'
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
