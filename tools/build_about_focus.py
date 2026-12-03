"""Build assets/about-focus-dark.svg and assets/about-focus-light.svg (1180x180)."""

from __future__ import annotations

from svg_common import ASSETS_DIR, FONT_STACK, THEMES, esc, load_profile


def render_about_focus(theme: str, profile: dict) -> str:
    """Render 2 side-by-side boxes (01 ABOUT | 02 FOCUS) with concise phrases and no paragraphs."""
    t = THEMES[theme]
    accent = t["accent_cyan"] if theme == "dark" else t["accent_blue"]
    idx_col = t["accent_amber"] if theme == "dark" else t["accent_blue"]
    aria = f"{profile['name']} — About and Focus overview."

    boxes = [
        (
            "01",
            "ABOUT",
            f"{profile['name']} · Firmware Developer",
            "System Architecture · Embedded Systems",
            24,
        ),
        (
            "02",
            "FOCUS",
            profile["focus"] or "Firmware × Hardware integration",
            "Deterministic Drivers · Hardware Interfaces",
            602,
        ),
    ]

    parts: list[str] = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" width="1180" height="180" viewBox="0 0 1180 180" '
        f'role="img" aria-label="{esc(aria)}">',
        f"<title>{esc(profile['name'])} — About &amp; Focus</title>",
        "<defs>",
        f'<linearGradient id="af-bg" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0%" stop-color="{t["bg0"]}"/>'
        f'<stop offset="100%" stop-color="{t["bg2"]}"/>'
        f"</linearGradient>",
        f'<pattern id="af-grid" width="24" height="24" patternUnits="userSpaceOnUse">'
        f'<path d="M 24 0 L 0 0 0 24" fill="none" stroke="{t["grid_line"]}" '
        f'stroke-width="0.7" stroke-opacity="{t["grid_opacity"]}"/>'
        f"</pattern>",
        "</defs>",
        f'<rect width="1180" height="180" rx="20" fill="url(#af-bg)"/>',
        f'<rect width="1180" height="180" rx="20" fill="url(#af-grid)"/>',
        f'<rect x="1" y="1" width="1178" height="178" rx="19" fill="none" stroke="{t["panel_border"]}" stroke-width="1.4"/>',
    ]

    for num, heading, line1, line2, bx in boxes:
        parts.append("<g>")
        parts.append(
            f'<rect x="{bx}" y="20" width="554" height="140" rx="14" '
            f'fill="{t["panel"]}" fill-opacity="{t["panel_opacity"]}" '
            f'stroke="{t["panel_border"]}" stroke-width="1.2"/>'
        )
        parts.append(
            f'<text x="{bx + 28}" y="54" font-family="{FONT_STACK}" font-size="16" '
            f'font-weight="700" fill="{idx_col}">{num}</text>'
        )
        parts.append(
            f'<text x="{bx + 28}" y="82" font-family="{FONT_STACK}" font-size="15" '
            f'font-weight="700" letter-spacing="1.4" fill="{t["text_primary"]}">{heading}</text>'
        )
        parts.append(
            f'<line x1="{bx + 28}" y1="94" x2="{bx + 120}" y2="94" '
            f'stroke="{accent}" stroke-width="1.2" opacity="0.6"/>'
        )
        parts.append(
            f'<text x="{bx + 28}" y="118" font-family="{FONT_STACK}" font-size="13.5" '
            f'fill="{t["text_secondary"]}">{esc(line1)}</text>'
        )
        parts.append(
            f'<text x="{bx + 28}" y="140" font-family="{FONT_STACK}" font-size="12.5" '
            f'fill="{t["text_muted"]}">{esc(line2)}</text>'
        )
        parts.append("</g>")

    parts.append("</svg>")
    return "\n".join(parts)


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    profile = load_profile()
    for theme in ("dark", "light"):
        out = ASSETS_DIR / f"about-focus-{theme}.svg"
        out.write_text(render_about_focus(theme, profile), encoding="utf-8")
        print(f"Wrote {out} ({out.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
