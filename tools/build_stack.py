"""Build 1180x120 stack-dark.svg and stack-light.svg with evenly distributed 52x52 logo tiles."""

from __future__ import annotations

from logos import render_logo_badge
from svg_common import ASSETS_DIR, FONT_STACK, THEMES, esc, load_profile


def _distribute_row(
    items: list[str],
    x_start: float,
    x_end: float,
    y: float,
    size: int,
    core: str,
    theme: str,
    t: dict[str, str],
) -> str:
    n = len(items)
    if n == 0:
        return ""
    step = (x_end - x_start - size) / max(n - 1, 1) if n > 1 else 0
    parts: list[str] = []
    for idx, item in enumerate(items):
        x = x_start + idx * step
        is_core = bool(core and item.lower() == core.lower())
        parts.append(render_logo_badge(item, x, y, size, theme, t, is_core=is_core))
    return "\n".join(parts)


def render_stack(theme: str, profile: dict) -> str:
    """Render tight 1180x120 Platforms & Languages strip with evenly spaced 52x52 tiles."""
    t = THEMES[theme]
    platforms = profile.get("platforms", [])
    languages = profile.get("languages", [])
    core = profile.get("core_platform", "")
    aria = f"{profile['name']} — Platforms and Languages logos."

    platform_logos = list(platforms)
    extras = ["FPGA", "KiCad", "LTspice"] if profile.get("show_fpga_board", True) else ["KiCad", "LTspice"]
    for extra in extras:
        if extra.lower() not in [p.lower() for p in platform_logos]:
            platform_logos.append(extra)

    parts: list[str] = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" width="1180" height="132" viewBox="0 0 1180 132" '
        f'role="img" aria-label="{esc(aria)}">',
        f"<title>{esc(profile['name'])} — Stack Logos</title>",
        "<defs>",
        f'<linearGradient id="stk-bg" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0%" stop-color="{t["bg0"]}"/>'
        f'<stop offset="100%" stop-color="{t["bg2"]}"/>'
        f"</linearGradient>",
        "</defs>",
        '<rect width="1180" height="132" rx="20" fill="url(#stk-bg)"/>',
        f'<rect x="1" y="1" width="1178" height="130" rx="19" fill="none" stroke="{t["panel_border"]}" stroke-width="1.4"/>',
        f'<line x1="590" y1="22" x2="590" y2="110" stroke="{t["panel_border"]}" stroke-width="1.2"/>',
        f'<text x="32" y="38" font-family="{FONT_STACK}" font-size="13" font-weight="600" '
        f'letter-spacing="1.6" fill="{t["text_muted"]}">PLATFORMS &amp; TOOLS</text>',
        _distribute_row(platform_logos, 32, 558, 54, 54, core, theme, t),
        f'<text x="622" y="38" font-family="{FONT_STACK}" font-size="13" font-weight="600" '
        f'letter-spacing="1.6" fill="{t["text_muted"]}">LANGUAGES</text>',
        _distribute_row(languages, 622, 1148, 54, 54, "", theme, t),
        "</svg>",
    ]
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
