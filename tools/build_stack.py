"""Build assets/stack-dark.svg and assets/stack-light.svg (1180x150) with logo-only badges."""

from __future__ import annotations

from logos import render_logo_badge
from svg_common import ASSETS_DIR, FONT_STACK, THEMES, esc, load_profile


def render_stack(theme: str, profile: dict) -> str:
    """Render side-by-side Platforms & Languages logo-only strip (no item words)."""
    t = THEMES[theme]
    platforms = profile.get("platforms", [])
    languages = profile.get("languages", [])
    core = profile.get("core_platform", "")
    aria = f"{profile['name']} — Platforms and Languages logos."

    parts: list[str] = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" width="1180" height="150" viewBox="0 0 1180 150" '
        f'role="img" aria-label="{esc(aria)}">',
        f"<title>{esc(profile['name'])} — Stack Logos</title>",
        "<defs>",
        f'<linearGradient id="stk-bg" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0%" stop-color="{t["bg0"]}"/>'
        f'<stop offset="100%" stop-color="{t["bg2"]}"/>'
        f"</linearGradient>",
        f'<pattern id="stk-grid" width="24" height="24" patternUnits="userSpaceOnUse">'
        f'<path d="M 24 0 L 0 0 0 24" fill="none" stroke="{t["grid_line"]}" '
        f'stroke-width="0.7" stroke-opacity="{t["grid_opacity"]}"/>'
        f"</pattern>",
        "</defs>",
        f'<rect width="1180" height="150" rx="20" fill="url(#stk-bg)"/>',
        f'<rect width="1180" height="150" rx="20" fill="url(#stk-grid)"/>',
        f'<rect x="1" y="1" width="1178" height="148" rx="19" fill="none" stroke="{t["panel_border"]}" stroke-width="1.4"/>',
    ]

    # Left box: PLATFORMS & BOARDS (logos only)
    platform_logos = list(platforms)
    extras = ["FPGA", "KiCad", "LTspice"] if profile.get("show_fpga_board", True) else ["KiCad", "LTspice"]
    for extra in extras:
        if extra.lower() not in [p.lower() for p in platform_logos]:
            platform_logos.append(extra)

    parts.append(
        f'<rect x="24" y="18" width="540" height="114" rx="14" '
        f'fill="{t["panel"]}" fill-opacity="{t["panel_opacity"]}" stroke="{t["panel_border"]}" stroke-width="1.2"/>'
    )
    parts.append(
        f'<text x="44" y="44" font-family="{FONT_STACK}" font-size="11" font-weight="600" '
        f'letter-spacing="1.4" fill="{t["text_muted"]}">PLATFORMS &amp; TOOLS</text>'
    )
    px = 44
    for item in platform_logos:
        is_core = bool(core and item.lower() == core.lower())
        parts.append(render_logo_badge(item, px, 60, 50, theme, t, is_core=is_core))
        px += 68

    # Right box: LANGUAGES (logos only)
    parts.append(
        f'<rect x="584" y="18" width="572" height="114" rx="14" '
        f'fill="{t["panel"]}" fill-opacity="{t["panel_opacity"]}" stroke="{t["panel_border"]}" stroke-width="1.2"/>'
    )
    parts.append(
        f'<text x="604" y="44" font-family="{FONT_STACK}" font-size="11" font-weight="600" '
        f'letter-spacing="1.4" fill="{t["text_muted"]}">LANGUAGES</text>'
    )
    lx = 604
    for item in languages:
        parts.append(render_logo_badge(item, lx, 60, 50, theme, t, is_core=False))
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
