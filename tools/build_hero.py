"""Build dark.svg and light.svg hero banners from data/profile.json."""

from __future__ import annotations

from svg_common import FONT_STACK, ROOT_DIR, THEMES, esc, load_profile


def _build_pcb_and_mcu(theme: str, t: dict[str, str], headline: str) -> str:
    """Render the right VISUAL.MAP panel (x: 724..1156) with centered QFP MCU, traces, pulses, and square wave."""
    dx = 700  # Shifted from left panel (x=24) to right panel (x=724)
    cx, cy = 240 + dx, 264
    body = 116
    half = body // 2
    x0, y0 = cx - half, cy - half
    x1, y1 = cx + half, cy + half

    pin_count = 14
    pitch = 8
    start_offset = -((pin_count - 1) * pitch) / 2

    parts: list[str] = []
    parts.append('<g id="visual-map">')
    parts.append(
        f'<rect x="{24 + dx}" y="80" width="432" height="506" rx="16" '
        f'fill="{t["panel"]}" fill-opacity="{t["panel_opacity"]}" '
        f'stroke="{t["panel_border"]}" stroke-width="1.2"'
        + (' filter="url(#soft-shadow)"' if theme == "light" else "")
        + "/>"
    )
    parts.append(
        f'<text x="{40 + dx}" y="106" font-family="{FONT_STACK}" font-size="11" '
        f'font-weight="600" letter-spacing="1.5" fill="{t["text_muted"]}">VISUAL.MAP</text>'
    )
    parts.append(
        f'<text x="{440 + dx}" y="106" text-anchor="end" font-family="{FONT_STACK}" font-size="10" '
        f'fill="{t["accent_cyan"] if theme == "dark" else t["accent_blue"]}">QFP-56 · REV 1.0</text>'
    )

    # Faint PCB copper traces fanning out from pins (45/90 deg)
    trace_paths = [
        f"M {cx - 36} {y0 - 12} L {cx - 36} 148 L {cx - 64} 120 L {64 + dx} 120",
        f"M {cx - 12} {y0 - 12} L {cx - 12} 136 L {cx + 12} 112",
        f"M {cx + 28} {y0 - 12} L {cx + 28} 152 L {cx + 68} 112 L {416 + dx} 112",
        f"M {x1 + 12} {cy - 36} L {348 + dx} {cy - 36} L {380 + dx} {cy - 68} L {432 + dx} {cy - 68}",
        f"M {x1 + 12} {cy + 4} L {364 + dx} {cy + 4} L {396 + dx} {cy + 36} L {432 + dx} {cy + 36}",
        f"M {x1 + 12} {cy + 36} L {340 + dx} {cy + 36} L {368 + dx} {cy + 64} L {424 + dx} {cy + 64}",
        f"M {cx + 36} {y1 + 12} L {cx + 36} 368 L {cx + 68} 400 L {416 + dx} 400",
        f"M {cx - 20} {y1 + 12} L {cx - 20} 376 L {cx - 52} 408 L {72 + dx} 408",
        f"M {x0 - 12} {cy + 28} L {124 + dx} {cy + 28} L {96 + dx} {cy + 56} L {48 + dx} {cy + 56}",
        f"M {x0 - 12} {cy - 20} L {116 + dx} {cy - 20} L {88 + dx} {cy - 48} L {48 + dx} {cy - 48}",
    ]
    vias = [
        (64 + dx, 120), (cx + 12, 112), (416 + dx, 112), (432 + dx, cy - 68),
        (432 + dx, cy + 36), (424 + dx, cy + 64), (416 + dx, 400), (72 + dx, 408),
        (48 + dx, cy + 56), (48 + dx, cy - 48), (116 + dx, cy - 20), (348 + dx, cy - 36),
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
        px = cx + offset - 2
        parts.append(f'<rect x="{px:.1f}" y="{y0 - 12}" width="4" height="12" rx="1" fill="{t["chip_pin"]}"/>')
        parts.append(f'<rect x="{px:.1f}" y="{y1}" width="4" height="12" rx="1" fill="{t["chip_pin"]}"/>')
        py = cy + offset - 2
        parts.append(f'<rect x="{x0 - 12}" y="{py:.1f}" width="12" height="4" rx="1" fill="{t["chip_pin"]}"/>')
        parts.append(f'<rect x="{x1}" y="{py:.1f}" width="12" height="4" rx="1" fill="{t["chip_pin"]}"/>')
    parts.append("</g>")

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
    parts.append(f'<circle cx="{x0 + 18}" cy="{y0 + 18}" r="3.5" fill="{t["accent_amber"]}"/>')
    parts.append(
        f'<text x="{cx}" y="{cy + 4}" text-anchor="middle" font-family="{FONT_STACK}" '
        f'font-size="12" font-weight="600" letter-spacing="1.2" fill="{t["text_primary"]}">MCU · CORE</text>'
    )
    parts.append("</g>")

    parts.append(
        f'<text x="{cx}" y="446" text-anchor="middle" font-family="{FONT_STACK}" '
        f'font-size="11" font-weight="600" letter-spacing="1.4" fill="{accent_edge}">[PROFILE / EMBEDDED]</text>'
    )
    parts.append(
        f'<text x="{cx}" y="470" text-anchor="middle" font-family="{FONT_STACK}" '
        f'font-size="12" fill="{t["text_secondary"]}">{esc(headline)}</text>'
    )
    parts.append(
        f'<text x="{cx}" y="496" text-anchor="middle" font-family="{FONT_STACK}" '
        f'font-size="12" fill="{t["accent_green"]}">~/bench $ flash --verify</text>'
    )

    wave_y = 540
    wave_amp = 10
    step = 24
    pts: list[str] = []
    for k in range(22):
        wx = 40 + dx + k * step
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
        f'<line x1="{40 + dx}" y1="{wave_y}" x2="{440 + dx}" y2="{wave_y}" stroke="{t["panel_border"]}" stroke-width="0.8" opacity="0.5"/>'
    )
    parts.append("</g>")
    return "\n".join(parts)


def _build_role_typing(roles: list[str], vx: int, vy: int, t: dict[str, str], theme: str) -> str:
    """Render SMIL character-by-character typing role rotation with tracking cursor."""
    if not roles:
        return ""
    char_w = 8.4
    slot_sec = 5.0
    total_dur = slot_sec * len(roles)
    accent = t["accent_cyan"] if theme == "dark" else t["accent_blue"]
    parts: list[str] = []

    for idx, role in enumerate(roles):
        n_chars = len(role)
        full_w = n_chars * char_w
        t_start = idx / len(roles)
        t_end = (idx + 1) / len(roles)
        span = t_end - t_start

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
            f'<text x="{vx}" y="{vy}" font-family="{FONT_STACK}" font-size="15" font-weight="500" '
            f'fill="{accent}" textLength="{full_w:.1f}" lengthAdjust="spacing" '
            f'clip-path="url(#{clip_id})" opacity="{"1" if idx == 0 else "0"}">'
            f"{esc(role)}"
            f'<animate attributeName="opacity" dur="{total_dur:.1f}s" repeatCount="indefinite" '
            f'calcMode="linear" keyTimes="{";".join(key_times)}" values="{";".join(opacities)}"/>'
            f"</text>"
        )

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
    """Render the left SYSTEM.INFO panel (x: 24..708), without platforms/languages."""
    lx = 140  # Right-aligned label x
    vx = 160  # Left-aligned value x

    parts: list[str] = []
    parts.append('<g id="system-info">')
    parts.append(
        f'<rect x="24" y="80" width="684" height="506" rx="16" '
        f'fill="{t["panel"]}" fill-opacity="{t["panel_opacity"]}" '
        f'stroke="{t["panel_border"]}" stroke-width="1.2"'
        + (' filter="url(#soft-shadow)"' if theme == "light" else "")
        + "/>"
    )
    parts.append(
        f'<text x="44" y="106" font-family="{FONT_STACK}" font-size="11" '
        f'font-weight="600" letter-spacing="1.5" fill="{t["text_muted"]}">SYSTEM.INFO</text>'
    )
    parts.append(
        f'<text x="44" y="142" font-family="{FONT_STACK}" font-size="14" fill="{t["accent_green"]}">'
        f'{esc(profile["host"])}:~$ <tspan fill="{t["text_primary"]}">./profile.sh</tspan></text>'
    )
    parts.append(f'<line x1="44" y1="158" x2="688" y2="158" stroke="{t["panel_border"]}" stroke-width="1" opacity="0.7"/>')

    y = 204
    parts.append(
        f'<text x="{lx}" y="{y}" text-anchor="end" font-family="{FONT_STACK}" font-size="12" '
        f'font-weight="600" fill="{t["text_muted"]}">&gt; NAME</text>'
    )
    parts.append(
        f'<text x="{vx}" y="{y}" font-family="{FONT_STACK}" font-size="23" font-weight="600" '
        f'fill="{t["text_primary"]}">{esc(profile["name"])}</text>'
    )

    y += 50
    parts.append(
        f'<text x="{lx}" y="{y}" text-anchor="end" font-family="{FONT_STACK}" font-size="12" '
        f'font-weight="600" fill="{t["text_muted"]}">&gt; ROLE</text>'
    )
    parts.append(_build_role_typing(profile["roles_rotating"], vx, y, t, theme))

    if profile["focus"]:
        y += 50
        parts.append(
            f'<text x="{lx}" y="{y}" text-anchor="end" font-family="{FONT_STACK}" font-size="12" '
            f'font-weight="600" fill="{t["text_muted"]}">&gt; FOCUS</text>'
        )
        parts.append(
            f'<text x="{vx}" y="{y}" font-family="{FONT_STACK}" font-size="14.5" '
            f'fill="{t["text_secondary"]}">{esc(profile["focus"])}</text>'
        )

    if profile["projects"]:
        proj_names = " · ".join(p["name"] for p in profile["projects"][:3])
        y += 50
        parts.append(
            f'<text x="{lx}" y="{y}" text-anchor="end" font-family="{FONT_STACK}" font-size="12" '
            f'font-weight="600" fill="{t["text_muted"]}">&gt; BUILDING</text>'
        )
        parts.append(
            f'<text x="{vx}" y="{y}" font-family="{FONT_STACK}" font-size="13" '
            f'fill="{t["text_secondary"]}">{esc(proj_names)}</text>'
        )

    if profile["links"]:
        link_x = vx
        for label_key, disp in (("github", "GitHub"), ("linkedin", "LinkedIn"), ("email", "Email")):
            if label_key in profile["links"]:
                parts.append(
                    f'<rect x="{link_x}" y="454" width="96" height="28" rx="6" '
                    f'fill="{t["pill_bg"]}" stroke="{t["pill_border"]}" stroke-width="1"/>'
                    f'<text x="{link_x + 48}" y="472" text-anchor="middle" font-family="{FONT_STACK}" '
                    f'font-size="12" fill="{t["text_secondary"]}">[ {disp} ]</text>'
                )
                link_x += 108

    parts.append(f'<line x1="44" y1="522" x2="688" y2="522" stroke="{t["panel_border"]}" stroke-width="0.8" opacity="0.6"/>')
    parts.append(
        f'<text x="44" y="566" font-family="{FONT_STACK}" font-size="11" fill="{t["text_muted"]}">'
        f'CORE: {esc(profile["core_platform"])}  ·  ARCH: EMBEDDED / RTOS  ·  STATUS: BUILDING</text>'
    )
    parts.append("</g>")
    return "\n".join(parts)


def render_hero(theme: str, profile: dict) -> str:
    """Render complete hero SVG for the given theme ('dark' or 'light')."""
    t = THEMES[theme]
    aria = f"{profile['name']} — {profile['headline']}."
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
        '<clipPath id="wave-clip"><rect x="740" y="520" width="400" height="44" rx="4"/></clipPath>',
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
        f'<circle cx="1012" cy="44" r="3.5" fill="{t["accent_green"]}">'
        f'<animate attributeName="opacity" values="1;0.25;1" dur="2.6s" repeatCount="indefinite"/></circle>',
        f'<circle cx="1028" cy="44" r="3.5" fill="{accent}">'
        f'<animate attributeName="opacity" values="0.3;1;0.3" dur="3.4s" repeatCount="indefinite"/></circle>',
        f'<circle cx="1044" cy="44" r="3.5" fill="{t["accent_amber"]}">'
        f'<animate attributeName="opacity" values="1;0.35;1" dur="4.1s" repeatCount="indefinite"/></circle>',
        f'<text x="1136" y="48" text-anchor="end" font-family="{FONT_STACK}" font-size="12" '
        f'font-weight="600" fill="{t["accent_green"]}">[ ONLINE ]</text>',
        "</g>",
    ]

    body_parts = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" width="1180" height="610" viewBox="0 0 1180 610" '
        f'role="img" aria-label="{esc(aria)}">',
        f"<title>{esc(profile['name'])} — {esc(profile['headline'])}</title>",
        "\n".join(defs),
        '<rect width="1180" height="610" rx="24" fill="url(#bg-grad)"/>',
        '<rect width="1180" height="610" rx="24" fill="url(#bg-grid)"/>',
        f'<rect x="1" y="1" width="1178" height="608" rx="23" fill="none" stroke="{t["panel_border"]}" stroke-width="1.5"/>',
        "\n".join(header),
        _build_system_info(theme, t, profile),
        _build_pcb_and_mcu(theme, t, profile["headline"]),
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
