"""Build assets/about-focus-dark.svg and assets/about-focus-light.svg (1180x160)."""

from __future__ import annotations

from svg_common import ASSETS_DIR, FONT_STACK, THEMES, esc, load_profile


def render_about_focus(theme: str, profile: dict) -> str:
    """Render minimalist 2-column About & Focus strip separated by a hairline divider."""
    t = THEMES[theme]
    idx_col = t["accent_cyan"] if theme == "dark" else t["accent_blue"]
    aria = f"{profile['name']} — About and Focus overview."

    boxes = [
        (
            "01",
            "ABOUT",
            f"{profile['name']} · Firmware Developer",
            "System Architecture · Embedded Systems",
            44,
        ),
        (
            "02",
            "FOCUS",
            profile["focus"] or "Firmware × Hardware integration",
            "Deterministic Drivers · Hardware Interfaces",
            620,
        ),
    ]

    parts: list[str] = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" width="1180" height="160" viewBox="0 0 1180 160" '
        f'role="img" aria-label="{esc(aria)}">',
        f"<title>{esc(profile['name'])} — About &amp; Focus</title>",
        "<defs>",
        f'<linearGradient id="af-bg" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0%" stop-color="{t["bg0"]}"/>'
        f'<stop offset="100%" stop-color="{t["bg2"]}"/>'
        f"</linearGradient>",
        "</defs>",
        f'<rect width="1180" height="160" rx="20" fill="url(#af-bg)"/>',
        f'<rect x="1" y="1" width="1178" height="158" rx="19" fill="none" stroke="{t["panel_border"]}" stroke-width="1"/>',
        f'<line x1="590" y1="28" x2="590" y2="132" stroke="{t["panel_border"]}" stroke-width="1"/>',
    ]

    for num, heading, line1, line2, bx in boxes:
        parts.append("<g>")
        parts.append(
            f'<text x="{bx}" y="44" font-family="{FONT_STACK}" font-size="11" '
            f'font-weight="600" letter-spacing="1.6" fill="{idx_col}">{num} · {heading}</text>'
        )
        parts.append(
            f'<text x="{bx}" y="82" font-family="{FONT_STACK}" font-size="14.5" font-weight="500" '
            f'fill="{t["text_primary"]}">{esc(line1)}</text>'
        )
        parts.append(
            f'<text x="{bx}" y="108" font-family="{FONT_STACK}" font-size="13" font-weight="400" '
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
