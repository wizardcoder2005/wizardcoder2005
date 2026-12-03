"""Build dark.svg and light.svg hero banners from data/profile.json."""

from __future__ import annotations

from pathlib import Path
from logos import render_logo_badge
from svg_common import FONT_STACK, ROOT_DIR, THEMES, esc, load_profile


def _build_pcb_and_mcu(theme: str, t: dict[str, str], headline: str) -> str:
    """Render the left VISUAL.MAP panel with centered QFP MCU, traces, pulses, and square wave."""
    cx, cy = 240, 264  # Centered inside left panel (x: 24..456, y: 80..586)
    body = 116
    half = body // 2
    x0, y0 = cx - half, cy - half
    x1, y1 = cx + half, cy + half

    # 14 pins per side, 8px pitch -> span = 13 * 8 = 104px, margin = 6px each side
    pin_count = 14
    pitch = 8
    start_offset = -((pin_count - 1) * pitch) / 2

    parts: list[str] = []
    parts.append('<g id="visual-map">')
    parts.append(
        f'<rect x="24" y="80" width="432" height="506" rx="16" '
        f'fill="{t["panel"]}" fill-opacity="{t["panel_opacity"]}" '
        f'stroke="{t["panel_border"]}" stroke-width="1.2"'
        + (' filter="url(#soft-shadow)"' if theme == "light" else "")
        + "/>"
    )
    parts.append(
        f'<text x="40" y="106" font-family="{FONT_STACK}" font-size="11" '
        f'font-weight="600" letter-spacing="1.5" fill="{t["text_muted"]}">VISUAL.MAP</text>'
    )
    parts.append(
        f'<text x="440" y="106" text-anchor="end" font-family="{FONT_STACK}" font-size="10" '
        f'fill="{t["accent_cyan"] if theme == "dark" else t["accent_blue"]}">QFP-56 · REV 1.0</text>'
    )

    # Faint PCB copper traces fanning out from pins (45/90 deg)
    trace_paths = [
        f"M {cx - 36} {y0 - 12} L {cx - 36} 148 L {cx - 64} 120 L 64 120",
        f"M {cx - 12} {y0 - 12} L {cx - 12} 136 L {cx + 12} 112",
        f"M {cx + 28} {y0 - 12} L {cx + 28} 152 L {cx + 68} 112 L 416 112",
        f"M {x1 + 12} {cy - 36} L 348 {cy - 36} L 380 {cy - 68} L 432 {cy - 68}",
        f"M {x1 + 12} {cy + 4} L 364 {cy + 4} L 396 {cy + 36} L 432 {cy + 36}",
        f"M {x1 + 12} {cy + 36} L 340 {cy + 36} L 368 {cy + 64} L 424 {cy + 64}",
        f"M {cx + 36} {y1 + 12} L {cx + 36} 368 L {cx + 68} 400 L 416 400",
        f"M {cx - 20} {y1 + 12} L {cx - 20} 376 L {cx - 52} 408 L 72 408",
        f"M {x0 - 12} {cy + 28} L 124 {cy + 28} L 96 {cy + 56} L 48 {cy + 56}",
        f"M {x0 - 12} {cy - 20} L 116 {cy - 20} L 88 {cy - 48} L 48 {cy - 48}",
    ]
    vias = [
        (64, 120), (cx + 12, 112), (416, 112), (432, cy - 68),
        (432, cy + 36), (424, cy + 64), (416, 400), (72, 408),
        (48, cy + 56), (48, cy - 48), (116, cy - 20), (348, cy - 36),
    ]

    parts.append('<g id="pcb-traces" opacity="0.16">')
    for idx, d in enumerate(trace_paths):
        parts.append(
            f'<path id="trace-{idx}" d="{d}" fill="none" stroke="{t["pcb_copper"]}" '
            f'stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>'
        )
    for vx, vy in vias:
        parts.append(
            f'<circle cx="{vx}" cy="{vy}" r="4.2" fill="none" stroke="{t["pcb_via"]}" stroke-width="1.4"/>'
        )
        parts.append(f'<circle cx="{vx}" cy="{vy}" r="1.4" fill="{t["pcb_copper"]}"/>')
    parts.append("</g>")

    # Animated signal pulses along 8 traces
    pulse_specs = [
        (0, "3.1s", "0.2s", t["accent_cyan"]),
        (2, "3.7s", "1.1s", t["accent_green"]),
        (3, "2.8s", "0.6s", t["accent_cyan"] if theme == "dark" else t["accent_blue"]),
        (4, "4.2s", "1.8s", t["accent_amber"]),
        (6, "3.5s", "0.9s", t["accent_green"]),
        (7, "2.9s", "2.1s", t["accent_cyan"]),
        (8, "3.9s", "0.4s", t["accent_amber"]),
        (9, "3.3s", "1.5s", t["accent_cyan"] if theme == "dark" else t["accent_blue"]),
    ]
    parts.append('<g id="signal-pulses">')
    for idx, dur, begin, color in pulse_specs:
        parts.append(
            f'<circle r="2.6" fill="{color}" opacity="0.9">'
            f'<animateMotion dur="{dur}" begin="{begin}" repeatCount="indefinite" '
            f'path="{trace_paths[idx]}"/>'
            f"</circle>"
        )
    parts.append("</g>")

    # QFP Pins (14 per side)
    parts.append('<g id="mcu-pins">')
    for i in range(pin_count):
        offset = start_offset + i * pitch
        # Top & Bottom pins
        px = cx + offset - 2
        parts.append(f'<rect x="{px:.1f}" y="{y0 - 12}" width="4" height="12" rx="1" fill="{t["chip_pin"]}"/>')
        parts.append(f'<rect x="{px:.1f}" y="{y1}" width="4" height="12" rx="1" fill="{t["chip_pin"]}"/>')
        # Left & Right pins
        py = cy + offset - 2
        parts.append(f'<rect x="{x0 - 12}" y="{py:.1f}" width="12" height="4" rx="1" fill="{t["chip_pin"]}"/>')
        parts.append(f'<rect x="{x1}" y="{py:.1f}" width="12" height="4" rx="1" fill="{t["chip_pin"]}"/>')
    parts.append("</g>")

    # Generic Pin Signal Labels
    pin_labels = [
        (cx - 36, y0 - 18, "middle", "SWDIO"),
        (cx, y0 - 18, "middle", "SWCLK"),
        (cx + 36, y0 - 18, "middle", "NRST"),
        (x1 + 18, cy - 34, "start", "TX"),
        (x1 + 18, cy - 10, "start", "RX"),
        (x1 + 18, cy + 14, "start", "SDA"),
        (x1 + 18, cy + 38, "start", "SCL"),
        (cx - 36, y1 + 26, "middle", "MOSI"),
        (cx, y1 + 26, "middle", "MISO"),
        (cx + 36, y1 + 26, "middle", "SCK"),
        (x0 - 18, cy - 18, "end", "3V3"),
        (x0 - 18, cy + 22, "end", "GND"),
    ]
    parts.append('<g id="pin-labels">')
    for lx, ly, anchor, lbl in pin_labels:
        parts.append(
            f'<text x="{lx}" y="{ly}" text-anchor="{anchor}" '
            f'font-family="{FONT_STACK}" font-size="9" fill="{t["text_muted"]}">{lbl}</text>'
        )
    parts.append("</g>")

    # MCU Package Body
    accent_edge = t["accent_cyan"] if theme == "dark" else t["accent_blue"]
    parts.append('<g id="mcu-package">')
    parts.append(
        f'<rect x="{x0}" y="{y0}" width="{body}" height="{body}" rx="8" '
        f'fill="{t["chip_body"]}" stroke="{accent_edge}" stroke-width="1.6"/>'
    )
    parts.append(
        f'<rect x="{x0 + 10}" y="{y0 + 10}" width="{body - 20}" height="{body - 20}" rx="4" '
        f'fill="none" stroke="{t["chip_bevel"]}" stroke-width="1"/>'
    )
    # Pin 1 indicator
    parts.append(f'<circle cx="{x0 + 18}" cy="{y0 + 18}" r="3.5" fill="{t["accent_amber"]}"/>')
    parts.append(
        f'<text x="{cx}" y="{cy + 4}" text-anchor="middle" font-family="{FONT_STACK}" '
        f'font-size="13" font-weight="700" letter-spacing="1.2" fill="{t["text_primary"]}">MCU · CORE</text>'
    )
    parts.append("</g>")

    # Captions under chip
    parts.append(
        f'<text x="{cx}" y="446" text-anchor="middle" font-family="{FONT_STACK}" '
        f'font-size="11" font-weight="600" letter-spacing="1.4" fill="{accent_edge}">[PROFILE / EMBEDDED]</text>'
    )
    parts.append(
        f'<text x="{cx}" y="470" text-anchor="middle" font-family="{FONT_STACK}" '
        f'font-size="12" fill="{t["text_secondary"]}" textLength="328" lengthAdjust="spacing">{esc(headline)}</text>'
    )
    parts.append(
        f'<text x="{cx}" y="496" text-anchor="middle" font-family="{FONT_STACK}" '
        f'font-size="12" fill="{t["accent_green"]}">~/bench $ flash --verify</text>'
    )

    # Slim scrolling square-wave strip at panel bottom
    wave_y = 540
    wave_amp = 10
    step = 24
    pts: list[str] = []
    for k in range(22):
        wx = 40 + k * step
        y_hi = wave_y - wave_amp
        y_lo = wave_y + wave_amp
        pts.append(f"{wx},{y_lo} {wx},{y_hi} {wx + step // 2},{y_hi} {wx + step // 2},{y_lo}")
    wave_d = "M " + " L ".join(pts)
    parts.append('<g clip-path="url(#wave-clip)">')
    parts.append(
        f'<path d="{wave_d}" fill="none" stroke="{t["accent_green"]}" stroke-width="1.5" opacity="0.7">'
        f'<animateTransform attributeName="transform" type="translate" '
        f'from="0 0" to="-48 0" dur="2.4s" repeatCount="indefinite"/>'
        f"</path>"
    )
    parts.append("</g>")
    parts.append(
        f'<line x1="40" y1="{wave_y}" x2="440" y2="{wave_y}" stroke="{t["panel_border"]}" stroke-width="0.8" opacity="0.5"/>'
    )
    parts.append("</g>")
    return "\n".join(parts)


def _build_logo_row(
    items: list[str],
    start_x: int,
    start_y: int,
    core_item: str,
    theme: str,
    t: dict[str, str],
) -> tuple[str, int]:
    """Render logo-only badges (no words) in a clean horizontal row."""
    size = 38
    gap = 12
    x = start_x
    parts: list[str] = []
    for idx, item in enumerate(items):
        is_core = bool(core_item and item.lower() == core_item.lower())
        float_dur = f"{3.4 + (idx % 3) * 0.6:.1f}s"
        parts.append("<g>")
        parts.append(
            f'<animateTransform attributeName="transform" type="translate" '
            f'values="0 0; 0 -1.5; 0 0" dur="{float_dur}" begin="{idx * 0.25:.2f}s" repeatCount="indefinite"/>'
        )
        parts.append(render_logo_badge(item, x, start_y, size, theme, t, is_core=is_core))
        parts.append("</g>")
        x += size + gap
    return "\n".join(parts), start_y + size


def _build_pills(
    items: list[str],
    start_x: int,
    start_y: int,
    core_item: str,
    theme: str,
    t: dict[str, str],
    led_color: str,
    max_x: int = 1132,
) -> tuple[str, int]:
    """Render pill badges wrapping cleanly within max_x. Returns (svg_markup, bottom_y)."""
    x = start_x
    y = start_y
    row_h = 34
    parts: list[str] = []
    for idx, item in enumerate(items):
        pill_w = max(68, len(item) * 9 + 34)
        if x + pill_w > max_x and x > start_x:
            x = start_x
            y += row_h
        is_core = bool(core_item and item.lower() == core_item.lower())
        bg = t["core_pill_bg"] if is_core else t["pill_bg"]
        border = t["core_pill_border"] if is_core else t["pill_border"]
        stroke_w = "1.4" if is_core else "1.0"
        dot_color = t["accent_amber"] if is_core else led_color
        float_dur = f"{3.4 + (idx % 3) * 0.6:.1f}s"

        parts.append("<g>")
        parts.append(
            f'<animateTransform attributeName="transform" type="translate" '
            f'values="0 0; 0 -1.5; 0 0" dur="{float_dur}" begin="{idx * 0.25:.2f}s" repeatCount="indefinite"/>'
        )
        parts.append(
            f'<rect x="{x}" y="{y}" width="{pill_w}" height="26" rx="13" '
            f'fill="{bg}" stroke="{border}" stroke-width="{stroke_w}"/>'
        )
        parts.append(f'<circle cx="{x + 13}" cy="{y + 13}" r="3" fill="{dot_color}"/>')
        parts.append(
            f'<text x="{x + 24}" y="{y + 17}" font-family="{FONT_STACK}" font-size="12" '
            f'font-weight="{"700" if is_core else "500"}" fill="{t["text_primary"]}">{esc(item)}</text>'
        )
        parts.append("</g>")
        x += pill_w + 10
    return "\n".join(parts), y + 26


def _build_role_typing(roles: list[str], vx: int, vy: int, t: dict[str, str], theme: str) -> str:
    """Render SMIL character-by-character typing role rotation with tracking cursor."""
    if not roles:
        return ""
    char_w = 9.0
    slot_sec = 5.0
    total_dur = slot_sec * len(roles)
    accent = t["accent_cyan"] if theme == "dark" else t["accent_blue"]
    parts: list[str] = []

    # Build clipPath rects and role texts
    for idx, role in enumerate(roles):
        n_chars = len(role)
        full_w = n_chars * char_w
        t_start = idx / len(roles)
        t_end = (idx + 1) / len(roles)
        span = t_end - t_start

        # Stepped clip width values
        key_times: list[str] = ["0"]
        clip_widths: list[str] = ["0"]
        opacities: list[str] = ["0"]

        if idx > 0:
            key_times.append(f"{t_start:.4f}")
            clip_widths.append("0")
            opacities.append("0")

        type_end = t_start + span * 0.45
        for c in range(1, n_chars + 1):
            kt = t_start + (type_end - t_start) * (c / n_chars)
            key_times.append(f"{kt:.4f}")
            clip_widths.append(f"{c * char_w:.1f}")
            opacities.append("1")

        hold_end = t_start + span * 0.88
        key_times.append(f"{hold_end:.4f}")
        clip_widths.append(f"{full_w:.1f}")
        opacities.append("1")

        fade_end = t_start + span * 0.98
        key_times.append(f"{fade_end:.4f}")
        clip_widths.append(f"{full_w:.1f}")
        opacities.append("0")

        if fade_end < 1.0:
            key_times.append("1")
            clip_widths.append("0")
            opacities.append("0")

        clip_id = f"role-clip-{idx}"
        parts.append(
            f'<clipPath id="{clip_id}">'
            f'<rect x="{vx}" y="{vy - 16}" width="{full_w:.1f}" height="22">'
            f'<animate attributeName="width" dur="{total_dur:.1f}s" repeatCount="indefinite" '
            f'calcMode="discrete" keyTimes="{";".join(key_times)}" values="{";".join(clip_widths)}"/>'
            f"</rect></clipPath>"
        )
        parts.append(
            f'<text x="{vx}" y="{vy}" font-family="{FONT_STACK}" font-size="15" font-weight="600" '
            f'fill="{accent}" textLength="{full_w:.1f}" lengthAdjust="spacing" '
            f'clip-path="url(#{clip_id})" opacity="{"1" if idx == 0 else "0"}">'
            f"{esc(role)}"
            f'<animate attributeName="opacity" dur="{total_dur:.1f}s" repeatCount="indefinite" '
            f'calcMode="linear" keyTimes="{";".join(key_times)}" values="{";".join(opacities)}"/>'
            f"</text>"
        )

    # Cursor tracking across all roles
    cursor_kt: list[str] = []
    cursor_x: list[str] = []
    for idx, role in enumerate(roles):
        n_chars = len(role)
        t_start = idx / len(roles)
        span = 1.0 / len(roles)
        type_end = t_start + span * 0.45
        cursor_kt.append(f"{t_start:.4f}")
        cursor_x.append(f"{vx:.1f}")
        for c in range(1, n_chars + 1):
            kt = t_start + (type_end - t_start) * (c / n_chars)
            cursor_kt.append(f"{kt:.4f}")
            cursor_x.append(f"{vx + c * char_w + 2:.1f}")
        hold_end = t_start + span * 0.96
        cursor_kt.append(f"{hold_end:.4f}")
        cursor_x.append(f"{vx + n_chars * char_w + 2:.1f}")
    if cursor_kt[-1] != "1.0000":
        cursor_kt.append("1")
        cursor_x.append(f"{vx:.1f}")

    parts.append(
        f'<rect x="{vx + len(roles[0]) * char_w + 2:.1f}" y="{vy - 13}" width="8" height="16" rx="1" fill="{t["accent_green"]}">'
        f'<animate attributeName="x" dur="{total_dur:.1f}s" repeatCount="indefinite" '
        f'calcMode="discrete" keyTimes="{";".join(cursor_kt)}" values="{";".join(cursor_x)}"/>'
        f'<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;0.49;0.5;1" dur="0.9s" repeatCount="indefinite"/>'
        f"</rect>"
    )
    return "\n".join(parts)


def _build_system_info(theme: str, t: dict[str, str], profile: dict) -> str:
    """Render the right SYSTEM.INFO panel."""
    lx = 588  # Right-aligned label x
    vx = 608  # Left-aligned value x
    accent = t["accent_cyan"] if theme == "dark" else t["accent_blue"]

    parts: list[str] = []
    parts.append('<g id="system-info">')
    parts.append(
        f'<rect x="472" y="80" width="684" height="506" rx="16" '
        f'fill="{t["panel"]}" fill-opacity="{t["panel_opacity"]}" '
        f'stroke="{t["panel_border"]}" stroke-width="1.2"'
        + (' filter="url(#soft-shadow)"' if theme == "light" else "")
        + "/>"
    )
    parts.append(
        f'<text x="492" y="106" font-family="{FONT_STACK}" font-size="11" '
        f'font-weight="600" letter-spacing="1.5" fill="{t["text_muted"]}">SYSTEM.INFO</text>'
    )
    parts.append(
        f'<text x="492" y="142" font-family="{FONT_STACK}" font-size="14" fill="{t["accent_green"]}">'
        f'{esc(profile["host"])}:~$ <tspan fill="{t["text_primary"]}">./profile.sh</tspan></text>'
    )
    parts.append(f'<line x1="492" y1="158" x2="1136" y2="158" stroke="{t["panel_border"]}" stroke-width="1" opacity="0.7"/>')

    y = 196
    # NAME
    parts.append(
        f'<text x="{lx}" y="{y}" text-anchor="end" font-family="{FONT_STACK}" font-size="12" '
        f'font-weight="700" fill="{t["text_muted"]}">&gt; NAME</text>'
    )
    parts.append(
        f'<text x="{vx}" y="{y}" font-family="{FONT_STACK}" font-size="22" font-weight="700" '
        f'fill="{t["text_primary"]}">{esc(profile["name"])}</text>'
    )

    # ROLE (rotating typed)
    y += 42
    parts.append(
        f'<text x="{lx}" y="{y}" text-anchor="end" font-family="{FONT_STACK}" font-size="12" '
        f'font-weight="700" fill="{t["text_muted"]}">&gt; ROLE</text>'
    )
    parts.append(_build_role_typing(profile["roles_rotating"], vx, y, t, theme))

    # FOCUS
    if profile["focus"]:
        y += 40
        parts.append(
            f'<text x="{lx}" y="{y}" text-anchor="end" font-family="{FONT_STACK}" font-size="12" '
            f'font-weight="700" fill="{t["text_muted"]}">&gt; FOCUS</text>'
        )
        parts.append(
            f'<text x="{vx}" y="{y}" font-family="{FONT_STACK}" font-size="14" '
            f'fill="{t["text_secondary"]}">{esc(profile["focus"])}</text>'
        )

    # PLATFORMS (logos only, no words)
    if profile["platforms"]:
        platform_logos = list(profile["platforms"])
        for extra in ("KiCad", "LTspice"):
            if extra.lower() not in [p.lower() for p in platform_logos]:
                platform_logos.append(extra)
        y += 48
        parts.append(
            f'<text x="{lx}" y="{y + 10}" text-anchor="end" font-family="{FONT_STACK}" font-size="12" '
            f'font-weight="700" fill="{t["text_muted"]}">&gt; PLATFORMS</text>'
        )
        logos_svg, bottom_y = _build_logo_row(
            platform_logos, vx, y - 14, profile["core_platform"], theme, t
        )
        parts.append(logos_svg)
        y = bottom_y + 28

    # LANG (logos only, no words)
    if profile["languages"]:
        parts.append(
            f'<text x="{lx}" y="{y + 10}" text-anchor="end" font-family="{FONT_STACK}" font-size="12" '
            f'font-weight="700" fill="{t["text_muted"]}">&gt; LANG</text>'
        )
        logos_svg, bottom_y = _build_logo_row(
            profile["languages"], vx, y - 14, "", theme, t
        )
        parts.append(logos_svg)
        y = bottom_y + 28

    # TOOLS (omitted if empty)
    if profile["tools"]:
        parts.append(
            f'<text x="{lx}" y="{y + 4}" text-anchor="end" font-family="{FONT_STACK}" font-size="12" '
            f'font-weight="700" fill="{t["text_muted"]}">&gt; TOOLS</text>'
        )
        pills_svg, bottom_y = _build_pills(
            profile["tools"][:6], vx, y - 14, "", theme, t, t["accent_amber"]
        )
        parts.append(pills_svg)
        y = bottom_y + 24

    # BUILDING (omitted if empty)
    if profile["projects"]:
        proj_names = " · ".join(p["name"] for p in profile["projects"][:4])
        parts.append(
            f'<text x="{lx}" y="{y}" text-anchor="end" font-family="{FONT_STACK}" font-size="12" '
            f'font-weight="700" fill="{t["text_muted"]}">&gt; BUILDING</text>'
        )
        parts.append(
            f'<text x="{vx}" y="{y}" font-family="{FONT_STACK}" font-size="13" '
            f'fill="{t["text_secondary"]}">{esc(proj_names)}</text>'
        )
        y += 32

    # LINKS (only if present)
    if profile["links"]:
        link_x = vx
        for label_key, disp in (("github", "GitHub"), ("linkedin", "LinkedIn"), ("email", "Email")):
            if label_key in profile["links"]:
                href = profile["links"][label_key]
                if label_key == "email" and not href.startswith("mailto:"):
                    href = f"mailto:{href}"
                parts.append(
                    f'<a href="{esc(href)}" target="_blank">'
                    f'<rect x="{link_x}" y="534" width="96" height="28" rx="6" '
                    f'fill="{t["pill_bg"]}" stroke="{t["pill_border"]}" stroke-width="1"/>'
                    f'<text x="{link_x + 48}" y="552" text-anchor="middle" font-family="{FONT_STACK}" '
                    f'font-size="12" fill="{t["text_secondary"]}">[ {disp} ]</text></a>'
                )
                link_x += 108

    # Subtle status footer
    parts.append(f'<line x1="492" y1="522" x2="1136" y2="522" stroke="{t["panel_border"]}" stroke-width="0.8" opacity="0.6"/>')
    parts.append(
        f'<text x="492" y="566" font-family="{FONT_STACK}" font-size="11" fill="{t["text_muted"]}">'
        f'CORE: {esc(profile["core_platform"])}  ·  ARCH: EMBEDDED / RTOS  ·  STATUS: BUILDING</text>'
    )
    parts.append("</g>")
    return "\n".join(parts)


def render_hero(theme: str, profile: dict) -> str:
    """Render complete hero SVG for the given theme ('dark' or 'light')."""
    t = THEMES[theme]
    aria = f"{profile['name']} — {profile['headline']}. Platforms: {', '.join(profile['platforms'])}."
    accent = t["accent_cyan"] if theme == "dark" else t["accent_blue"]

    defs = [
        "<defs>",
        f'<linearGradient id="bg-grad" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0%" stop-color="{t["bg0"]}"/>'
        f'<stop offset="50%" stop-color="{t["bg1"]}"/>'
        f'<stop offset="100%" stop-color="{t["bg2"]}"/>'
        f"</linearGradient>",
        f'<pattern id="bg-grid" width="24" height="24" patternUnits="userSpaceOnUse">'
        f'<path d="M 24 0 L 0 0 0 24" fill="none" stroke="{t["grid_line"]}" '
        f'stroke-width="0.8" stroke-opacity="{t["grid_opacity"]}"/>'
        f"</pattern>",
        '<clipPath id="wave-clip"><rect x="40" y="520" width="400" height="44" rx="4"/></clipPath>',
    ]
    if theme == "dark":
        defs.append(
            '<pattern id="scanlines" width="4" height="4" patternUnits="userSpaceOnUse">'
            '<rect width="4" height="1" fill="#FFFFFF" fill-opacity="0.03"/>'
            "</pattern>"
        )
    else:
        defs.append(
            '<filter id="soft-shadow" x="-5%" y="-5%" width="110%" height="110%">'
            '<feDropShadow dx="0" dy="4" stdDeviation="6" flood-color="#0F172A" flood-opacity="0.06"/>'
            "</filter>"
        )
    defs.append("</defs>")

    header = [
        '<g id="header-bar">',
        f'<rect x="24" y="24" width="1132" height="40" rx="12" fill="{t["panel"]}" '
        f'fill-opacity="{t["panel_opacity"]}" stroke="{t["panel_border"]}" stroke-width="1"/>',
        f'<circle cx="48" cy="44" r="5" fill="#EF4444" opacity="0.85"/>',
        f'<circle cx="66" cy="44" r="5" fill="{t["accent_amber"]}" opacity="0.85"/>',
        f'<circle cx="84" cy="44" r="5" fill="{t["accent_green"]}" opacity="0.85"/>',
        f'<text x="108" y="48" font-family="{FONT_STACK}" font-size="13" font-weight="600" '
        f'fill="{t["text_primary"]}">{esc(profile["host"])}:~</text>',
        # Status LEDs + [ ONLINE ]
        f'<circle cx="1012" cy="44" r="3.5" fill="{t["accent_green"]}">'
        f'<animate attributeName="opacity" values="1;0.25;1" dur="2.6s" repeatCount="indefinite"/></circle>',
        f'<circle cx="1028" cy="44" r="3.5" fill="{accent}">'
        f'<animate attributeName="opacity" values="0.3;1;0.3" dur="3.4s" repeatCount="indefinite"/></circle>',
        f'<circle cx="1044" cy="44" r="3.5" fill="{t["accent_amber"]}">'
        f'<animate attributeName="opacity" values="1;0.35;1" dur="4.1s" repeatCount="indefinite"/></circle>',
        f'<text x="1136" y="48" text-anchor="end" font-family="{FONT_STACK}" font-size="12" '
        f'font-weight="700" fill="{t["accent_green"]}">[ ONLINE ]</text>',
        "</g>",
    ]

    body_parts = [
        f'<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" width="1180" height="610" viewBox="0 0 1180 610" '
        f'role="img" aria-label="{esc(aria)}">',
        f"<title>{esc(profile['name'])} — {esc(profile['headline'])}</title>",
        "\n".join(defs),
        f'<rect width="1180" height="610" rx="24" fill="url(#bg-grad)"/>',
        f'<rect width="1180" height="610" rx="24" fill="url(#bg-grid)"/>',
        f'<rect x="1" y="1" width="1178" height="608" rx="23" fill="none" stroke="{t["panel_border"]}" stroke-width="1.5"/>',
        "\n".join(header),
        _build_pcb_and_mcu(theme, t, profile["headline"]),
        _build_system_info(theme, t, profile),
    ]
    if theme == "dark":
        body_parts.append('<rect width="1180" height="610" rx="24" fill="url(#scanlines)" pointer-events="none"/>')
    body_parts.append("</svg>")
    return "\n".join(body_parts)


def main() -> None:
    profile = load_profile()
    for theme, filename in (("dark", "dark.svg"), ("light", "light.svg")):
        out = ROOT_DIR / filename
        out.write_text(render_hero(theme, profile), encoding="utf-8")
        print(f"Wrote {out} ({out.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
