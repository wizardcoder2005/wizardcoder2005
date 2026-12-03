"""Build 1180x152 about-focus-dark.svg and about-focus-light.svg with readable header/subheader/body hierarchy."""

from __future__ import annotations

from svg_common import ASSETS_DIR, FONT_STACK, THEMES, esc, load_profile


def render_about_focus(theme: str, profile: dict) -> str:
    """Render 1180x152 2-column About & Focus strip."""
    t = THEMES[theme]
    idx_col = t["accent_cyan"] if theme == "dark" else t["accent_blue"]
    aria = f"{profile['name']} — About and Focus overview."

    boxes = [
        (
            "01",
            "ABOUT",
            f"{profile['name']} · Firmware Developer",
            "System Architecture · Embedded Systems",
            "Bare-Metal · RTOS · Hardware-Software Integration",
            44,
        ),
        (
            "02",
            "FOCUS",
            profile["focus"] or "Firmware × Hardware integration",
            "Deterministic Drivers · Interrupt-Driven Data Paths",
            "Peripheral Buses · Modular Control Loops",
            620,
        ),
    ]

    parts: list[str] = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" width="1180" height="152" viewBox="0 0 1180 152" '
        f'role="img" aria-label="{esc(aria)}">',
        f"<title>{esc(profile['name'])} — About &amp; Focus</title>",
        "<defs>",
        f'<linearGradient id="af-bg" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0%" stop-color="{t["bg0"]}"/>'
        f'<stop offset="100%" stop-color="{t["bg2"]}"/>'
        f"</linearGradient>",
        "</defs>",
        '<rect width="1180" height="152" rx="20" fill="url(#af-bg)"/>',
        f'<rect x="1" y="1" width="1178" height="150" rx="19" fill="none" stroke="{t["panel_border"]}" stroke-width="1.4"/>',
        f'<line x1="590" y1="22" x2="590" y2="130" stroke="{t["panel_border"]}" stroke-width="1.2"/>',
    ]

    for num, heading, line1, line2, line3, bx in boxes:
        parts.append("<g>")
        parts.append(
            f'<text x="{bx}" y="38" font-family="{FONT_STACK}" font-size="13" '
            f'font-weight="600" letter-spacing="1.6" fill="{idx_col}">{num} · {heading}</text>'
        )
        parts.append(
            f'<text x="{bx}" y="68" font-family="{FONT_STACK}" font-size="17" font-weight="600" '
            f'fill="{t["text_primary"]}">{esc(line1)}</text>'
        )
        parts.append(
            f'<text x="{bx}" y="96" font-family="{FONT_STACK}" font-size="15" font-weight="400" '
            f'fill="{t["text_secondary"]}">{esc(line2)}</text>'
        )
        parts.append(
            f'<text x="{bx}" y="122" font-family="{FONT_STACK}" font-size="15" font-weight="400" '
            f'fill="{t["text_muted"]}">{esc(line3)}</text>'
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
