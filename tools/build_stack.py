"""Build assets/stack-dark.svg and assets/stack-light.svg (1180x140) with logo-only badges."""

from __future__ import annotations

from logos import render_logo_badge
from svg_common import ASSETS_DIR, FONT_STACK, THEMES, esc, load_profile


def render_stack(theme: str, profile: dict) -> str:
    """Render minimalist side-by-side Platforms & Languages logo-only strip."""
    t = THEMES[theme]
    platforms = profile.get("platforms", [])
    languages = profile.get("languages", [])
    core = profile.get("core_platform", "")
    aria = f"{profile['name']} — Platforms and Languages logos."

    parts: list[str] = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" width="1180" height="140" viewBox="0 0 1180 140" '
        f'role="img" aria-label="{esc(aria)}">',
        f"<title>{esc(profile['name'])} — Stack Logos</title>",
        "<defs>",
        f'<linearGradient id="stk-bg" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0%" stop-color="{t["bg0"]}"/>'
        f'<stop offset="100%" stop-color="{t["bg2"]}"/>'
        f"</linearGradient>",
        "</defs>",
        f'<rect width="1180" height="140" rx="20" fill="url(#stk-bg)"/>',
        f'<rect x="1" y="1" width="1178" height="138" rx="19" fill="none" stroke="{t["panel_border"]}" stroke-width="1"/>',
        f'<line x1="576" y1="24" x2="576" y2="116" stroke="{t["panel_border"]}" stroke-width="1"/>',
    ]

    platform_logos = list(platforms)
    extras = ["FPGA", "KiCad", "LTspice"] if profile.get("show_fpga_board", True) else ["KiCad", "LTspice"]
    for extra in extras:
        if extra.lower() not in [p.lower() for p in platform_logos]:
            platform_logos.append(extra)

    parts.append(
        f'<text x="44" y="40" font-family="{FONT_STACK}" font-size="10.5" font-weight="600" '
        f'letter-spacing="1.6" fill="{t["text_muted"]}">PLATFORMS &amp; TOOLS</text>'
    )
    px = 44
    for item in platform_logos:
        is_core = bool(core and item.lower() == core.lower())
        parts.append(render_logo_badge(item, px, 56, 48, theme, t, is_core=is_core))
        px += 68

    parts.append(
        f'<text x="612" y="40" font-family="{FONT_STACK}" font-size="10.5" font-weight="600" '
        f'letter-spacing="1.6" fill="{t["text_muted"]}">LANGUAGES</text>'
    )
    lx = 612
    for item in languages:
        parts.append(render_logo_badge(item, lx, 56, 48, theme, t, is_core=False))
        lx += 72

    parts.append("</svg>")
    return "\n".join(parts)


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    profile = load_profile()
    for theme in ("dark", "light"):
        out = ASSETS_DIR / f"stack-{theme}.svg"
        out.write_text(render_stack(theme, profile), encoding="utf-8")
        print(f"Wrote {out} ({out.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
