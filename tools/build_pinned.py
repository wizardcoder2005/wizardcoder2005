"""Build 1180x204 pinned-dark.svg and pinned-light.svg with readable card typography."""

from __future__ import annotations

from svg_common import ASSETS_DIR, FONT_STACK, THEMES, esc, load_profile


def render_pinned(theme: str, profile: dict) -> str:
    """Render 1180x204 Pinned Repositories card strip (16px card padding)."""
    t = THEMES[theme]
    projects = profile.get("projects", [])
    aria = f"{profile['name']} — Pinned Repositories."

    parts: list[str] = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" width="1180" height="204" viewBox="0 0 1180 204" '
        f'role="img" aria-label="{esc(aria)}">',
        f"<title>{esc(profile['name'])} — Pinned Repositories</title>",
        "<defs>",
        f'<linearGradient id="pin-bg" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0%" stop-color="{t["bg0"]}"/>'
        f'<stop offset="100%" stop-color="{t["bg2"]}"/>'
        f"</linearGradient>",
        "</defs>",
        '<rect width="1180" height="204" rx="20" fill="url(#pin-bg)"/>',
        f'<rect x="1" y="1" width="1178" height="202" rx="19" fill="none" stroke="{t["panel_border"]}" stroke-width="1.4"/>',
        f'<text x="28" y="36" font-family="{FONT_STACK}" font-size="13.5" font-weight="600" '
        f'letter-spacing="1.4" fill="{t["text_primary"]}">PINNED.REPOSITORIES</text>',
        f'<text x="1152" y="36" text-anchor="end" font-family="{FONT_STACK}" font-size="12.5" '
        f'fill="{t["text_muted"]}">ACTIVE WORKSPACE</text>',
    ]

    card_w = 269
    card_h = 132
    gap = 16
    start_x = 28
    y = 52

    for i in range(4):
        cx = start_x + i * (card_w + gap)
        if i < len(projects):
            proj = projects[i]
            name = proj["name"]
            desc = proj["desc"] or "Firmware & hardware module"
            words = desc.split()
            line1, line2 = "", ""
            for w in words:
                if len(line1) + len(w) + 1 <= 29:
                    line1 = f"{line1} {w}".strip()
                elif len(line2) + len(w) + 1 <= 29:
                    line2 = f"{line2} {w}".strip()
            disp_name = name if len(name) <= 21 else name[:19] + "…"
            parts.append(
                f'<rect x="{cx}" y="{y}" width="{card_w}" height="{card_h}" rx="12" '
                f'fill="{t["panel"]}" fill-opacity="{t["panel_opacity"]}" '
                f'stroke="{t["panel_border"]}" stroke-width="1.2"/>'
                f'<circle cx="{cx + 18}" cy="{y + 26}" r="3.5" fill="{t["accent_green"]}"/>'
                f'<text x="{cx + 28}" y="{y + 31}" font-family="{FONT_STACK}" font-size="15.5" '
                f'font-weight="600" fill="{t["text_primary"]}">{esc(disp_name)}</text>'
                f'<text x="{cx + 16}" y="{y + 58}" font-family="{FONT_STACK}" font-size="13.5" '
                f'fill="{t["text_secondary"]}">{esc(line1)}</text>'
                f'<text x="{cx + 16}" y="{y + 78}" font-family="{FONT_STACK}" font-size="13.5" '
                f'fill="{t["text_muted"]}">{esc(line2)}</text>'
                f'<circle cx="{cx + 20}" cy="{y + card_h - 20}" r="2.8" fill="{t["accent_amber"]}"/>'
                f'<text x="{cx + 30}" y="{y + card_h - 16}" font-family="{FONT_STACK}" '
                f'font-size="12.5" fill="{t["text_muted"]}">building</text>'
            )
        else:
            parts.append(
                f'<rect x="{cx}" y="{y}" width="{card_w}" height="{card_h}" rx="12" '
                f'fill="{t["panel"]}" fill-opacity="0.18" '
                f'stroke="{t["panel_border"]}" stroke-width="1" stroke-dasharray="4 4"/>'
                f'<text x="{cx + 16}" y="{y + 30}" font-family="{FONT_STACK}" font-size="14" '
                f'font-weight="600" fill="{t["text_muted"]}">SLOT 0{i + 1}</text>'
                f'<text x="{cx + 16}" y="{y + 60}" font-family="{FONT_STACK}" font-size="13" '
                f'fill="{t["text_muted"]}">No repository pinned</text>'
            )

    parts.append("</svg>")
    return "\n".join(parts)


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    profile = load_profile()
    for theme in ("dark", "light"):
        out = ASSETS_DIR / f"projects-{theme}.svg"
        out.write_text(render_pinned(theme, profile), encoding="utf-8")
        print(f"Wrote {out} ({out.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
