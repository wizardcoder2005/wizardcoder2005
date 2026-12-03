"""Build assets/pinned-dark.svg and assets/pinned-light.svg (1180x220)."""

from __future__ import annotations

from svg_common import ASSETS_DIR, FONT_STACK, THEMES, esc, load_profile


def render_pinned(theme: str, profile: dict) -> str:
    """Render Pinned Repositories card strip (reads confirmed projects from profile.json)."""
    t = THEMES[theme]
    accent = t["accent_cyan"] if theme == "dark" else t["accent_blue"]
    projects = profile.get("projects", [])
    aria = f"{profile['name']} — Pinned Repositories."

    parts: list[str] = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" width="1180" height="220" viewBox="0 0 1180 220" '
        f'role="img" aria-label="{esc(aria)}">',
        f"<title>{esc(profile['name'])} — Pinned Repositories</title>",
        "<defs>",
        f'<linearGradient id="pin-bg" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0%" stop-color="{t["bg0"]}"/>'
        f'<stop offset="100%" stop-color="{t["bg2"]}"/>'
        f"</linearGradient>",
        f'<pattern id="pin-grid" width="24" height="24" patternUnits="userSpaceOnUse">'
        f'<path d="M 24 0 L 0 0 0 24" fill="none" stroke="{t["grid_line"]}" '
        f'stroke-width="0.7" stroke-opacity="{t["grid_opacity"]}"/>'
        f"</pattern>",
        "</defs>",
        f'<rect width="1180" height="220" rx="20" fill="url(#pin-bg)"/>',
        f'<rect width="1180" height="220" rx="20" fill="url(#pin-grid)"/>',
        f'<rect x="1" y="1" width="1178" height="218" rx="19" fill="none" stroke="{t["panel_border"]}" stroke-width="1.4"/>',
        f'<text x="32" y="36" font-family="{FONT_STACK}" font-size="13" font-weight="700" '
        f'letter-spacing="1.4" fill="{t["text_primary"]}">PINNED.REPOSITORIES</text>',
        f'<text x="1148" y="36" text-anchor="end" font-family="{FONT_STACK}" font-size="11" '
        f'fill="{t["text_muted"]}">ACTIVE WORKSPACE</text>',
    ]

    card_w = 266
    card_h = 136
    gap = 18
    start_x = 32
    y = 56

    for i in range(4):
        cx = start_x + i * (card_w + gap)
        if i < len(projects):
            proj = projects[i]
            name = proj["name"]
            desc = proj["desc"] or "Firmware & hardware module"
            url = proj["url"]
            # Wrap description cleanly into up to 2 lines (max ~32 chars each)
            words = desc.split()
            line1, line2 = "", ""
            for w in words:
                if len(line1) + len(w) + 1 <= 32:
                    line1 = f"{line1} {w}".strip()
                elif len(line2) + len(w) + 1 <= 32:
                    line2 = f"{line2} {w}".strip()
            disp_name = name if len(name) <= 23 else name[:21] + "…"
            card_inner = (
                f'<rect x="{cx}" y="{y}" width="{card_w}" height="{card_h}" rx="12" '
                f'fill="{t["panel"]}" fill-opacity="{t["panel_opacity"]}" '
                f'stroke="{accent}" stroke-width="1.2"/>'
                f'<circle cx="{cx + 20}" cy="{y + 26}" r="4" fill="{t["accent_green"]}"/>'
                f'<text x="{cx + 32}" y="{y + 30}" font-family="{FONT_STACK}" font-size="13.5" '
                f'font-weight="700" fill="{t["text_primary"]}">{esc(disp_name)}</text>'
                f'<text x="{cx + 18}" y="{y + 56}" font-family="{FONT_STACK}" font-size="11.5" '
                f'fill="{t["text_secondary"]}">{esc(line1)}</text>'
                f'<text x="{cx + 18}" y="{y + 74}" font-family="{FONT_STACK}" font-size="11.5" '
                f'fill="{t["text_secondary"]}">{esc(line2)}</text>'
                f'<rect x="{cx + 18}" y="{y + 96}" width="76" height="22" rx="11" '
                f'fill="{t["pill_bg"]}" stroke="{t["accent_amber"]}" stroke-width="0.9"/>'
                f'<text x="{cx + 56}" y="{y + 111}" text-anchor="middle" font-family="{FONT_STACK}" '
                f'font-size="10.5" fill="{t["accent_amber"]}">building</text>'
            )
            parts.append(card_inner)
        else:
            parts.append(
                f'<rect x="{cx}" y="{y}" width="{card_w}" height="{card_h}" rx="12" '
                f'fill="{t["panel"]}" fill-opacity="0.18" '
                f'stroke="{t["panel_border"]}" stroke-width="1.1" stroke-dasharray="4 4"/>'
                f'<text x="{cx + 18}" y="{y + 30}" font-family="{FONT_STACK}" font-size="12" '
                f'font-weight="700" fill="{t["text_muted"]}">SLOT 0{i + 1}</text>'
                f'<text x="{cx + 18}" y="{y + 64}" font-family="{FONT_STACK}" font-size="12" '
                f'fill="{t["text_muted"]}">No repository pinned</text>'
                f'<text x="{cx + 18}" y="{y + 108}" font-family="{FONT_STACK}" font-size="10.5" '
                f'fill="{t["text_muted"]}" opacity="0.8">Add in data/profile.json</text>'
            )

    parts.append("</svg>")
    return "\n".join(parts)


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    profile = load_profile()
    for theme in ("dark", "light"):
        out = ASSETS_DIR / f"pinned-{theme}.svg"
        out.write_text(render_pinned(theme, profile), encoding="utf-8")
        print(f"Wrote {out} ({out.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
