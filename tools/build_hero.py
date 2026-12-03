"""Build 1180x520 dark.svg and light.svg with tight spacing and MCU protocol frame."""

from __future__ import annotations

from svg_common import FONT_STACK, ROOT_DIR, THEMES, esc, load_profile

MONO_STACK = "ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace"

# Clockwise slot definitions around the protocol frame:
# (default_name, side, frac, pin_labels_list)
PROTOCOL_SLOTS: list[tuple[str, str, float, list[str]]] = [
    ("SWD", "top", 0.30, ["SWDIO", "SWCLK", "NRST"]),
    ("USB", "top", 0.70, ["D+", "D−"]),
    ("UART", "right", 0.30, ["TX", "RX"]),
    ("I2C", "right", 0.70, ["SDA", "SCL"]),
    ("SPI", "bottom", 0.70, ["MOSI", "MISO", "SCK"]),
    ("I2S", "bottom", 0.30, ["WS", "SD"]),
    ("CAN", "left", 0.70, ["CANH", "CANL"]),
    ("PWR", "left", 0.30, ["3V3", "GND"]),
]


def _build_pcb_and_mcu(theme: str, t: dict[str, str], profile: dict) -> str:
    """Render the right VISUAL.MAP panel (x: 724..1156, y: 76..500) with enlarged MCU and protocol frame."""
    px0, py0, pw, ph = 724, 76, 432, 424
    cx, cy = px0 + pw // 2, 248  # Centered in panel above caption

    # Enlarged MCU (~15% larger: 132x132)
    body = 132
    half = body // 2
    x0, y0 = cx - half, cy - half
    x1, y1 = cx + half, cy + half

    pin_count = 14
    pitch = 8.5
    start_offset = -((pin_count - 1) * pitch) / 2
    pin_len = 11

    # Protocol frame (~78% inner width=300, ~62% inner height=234)
    fw, fh = 304, 236
    fx0, fy0 = cx - fw // 2, cy - fh // 2
    fx1, fy1 = fx0 + fw, fy0 + fh

    accent = t["accent_cyan"] if theme == "dark" else t["accent_blue"]
    tag_fill = t["bg1"] if theme == "dark" else "#FFFFFF"
    hairline = t["panel_border"]

    parts: list[str] = ['<g id="visual-map">']
    parts.append(
        f'<rect x="{px0}" y="{py0}" width="{pw}" height="{ph}" rx="16" '
        f'fill="{t["panel"]}" fill-opacity="{t["panel_opacity"]}" '
        f'stroke="{hairline}" stroke-width="1.2"'
        + (' filter="url(#soft-shadow)"' if theme == "light" else "")
        + "/>"
    )
    parts.append(
        f'<text x="{px0 + 24}" y="{py0 + 28}" font-family="{FONT_STACK}" font-size="13" '
        f'font-weight="600" letter-spacing="1.5" fill="{t["text_muted"]}">VISUAL.MAP</text>'
    )

    # Faint PCB copper traces starting at the frame edge and running outward to end vias (>=4px from tags)
    traces = [
        f"M {fx0 + 24} {fy0} L {fx0 + 24} 112 L {px0 + 24} 112",
        f"M {fx1 - 24} {fy0} L {fx1 - 24} 112 L {px0 + pw - 24} 112",
        f"M {fx1} {fy0 + 22} L {px0 + pw - 24} {fy0 + 22}",
        f"M {fx1} {fy1 - 22} L {px0 + pw - 24} {fy1 - 22}",
        f"M {fx0 + 24} {fy1} L {fx0 + 24} 380 L {px0 + 24} 380",
        f"M {fx0} {fy0 + 22} L {px0 + 24} {fy0 + 22}",
    ]
    vias = [
        (px0 + 24, 112),
        (px0 + pw - 24, 112),
        (px0 + pw - 24, fy0 + 22),
        (px0 + pw - 24, fy1 - 22),
        (px0 + 24, 380),
        (px0 + 24, fy0 + 22),
    ]
    parts.append('<g id="pcb-traces" opacity="0.18">')
    for d in traces:
        parts.append(
            f'<path d="{d}" fill="none" stroke="{t["pcb_copper"]}" '
            f'stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"/>'
        )
    for vx, vy in vias:
        parts.append(f'<circle cx="{vx}" cy="{vy}" r="3.8" fill="none" stroke="{t["pcb_via"]}" stroke-width="1.2"/>')
        parts.append(f'<circle cx="{vx}" cy="{vy}" r="1.2" fill="{t["pcb_copper"]}"/>')
    parts.append("</g>")

    # Single traveling pulse along one outward trace
    parts.append(
        f'<circle r="2.6" fill="{accent}" opacity="0.9">'
        f'<animateMotion dur="8.5s" repeatCount="indefinite" path="{traces[0]}"/>'
        f"</circle>"
    )

    # Protocol Frame (dashed 6 4, 1px hairline at ~16% opacity relative to text or subtle border)
    parts.append(
        f'<rect x="{fx0}" y="{fy0}" width="{fw}" height="{fh}" rx="12" '
        f'fill="none" stroke="{t["text_muted"]}" stroke-opacity="0.24" stroke-width="1" stroke-dasharray="6 4"/>'
    )
    # Four L-shaped corner registration ticks (10px arms, 1.5px, accent at ~70% opacity)
    arm = 10
    corners = [
        f"M {fx0} {fy0 + arm} L {fx0} {fy0} L {fx0 + arm} {fy0}",
        f"M {fx1 - arm} {fy0} L {fx1} {fy0} L {fx1} {fy0 + arm}",
        f"M {fx0} {fy1 - arm} L {fx0} {fy1} L {fx0 + arm} {fy1}",
        f"M {fx1 - arm} {fy1} L {fx1} {fy1} L {fx1} {fy1 - arm}",
    ]
    for cd in corners:
        parts.append(
            f'<path d="{cd}" fill="none" stroke="{accent}" stroke-opacity="0.7" '
            f'stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>'
        )

    # QFP Pins (14 per side)
    parts.append('<g id="mcu-pins">')
    for i in range(pin_count):
        off = start_offset + i * pitch
        px = cx + off - 1.8
        parts.append(f'<rect x="{px:.1f}" y="{y0 - pin_len}" width="3.6" height="{pin_len}" rx="0.8" fill="{t["chip_pin"]}"/>')
        parts.append(f'<rect x="{px:.1f}" y="{y1}" width="3.6" height="{pin_len}" rx="0.8" fill="{t["chip_pin"]}"/>')
        py = cy + off - 1.8
        parts.append(f'<rect x="{x0 - pin_len}" y="{py:.1f}" width="{pin_len}" height="3.6" rx="0.8" fill="{t["chip_pin"]}"/>')
        parts.append(f'<rect x="{x1}" y="{py:.1f}" width="{pin_len}" height="3.6" rx="0.8" fill="{t["chip_pin"]}"/>')
    parts.append("</g>")

    # MCU Package Body
    parts.append('<g id="mcu-package">')
    parts.append(
        f'<rect x="{x0}" y="{y0}" width="{body}" height="{body}" rx="8" '
        f'fill="{t["chip_body"]}" stroke="{accent}" stroke-width="1.6"/>'
    )
    parts.append(
        f'<rect x="{x0 + 10}" y="{y0 + 10}" width="{body - 20}" height="{body - 20}" rx="4" '
        f'fill="none" stroke="{t["chip_bevel"]}" stroke-width="1"/>'
    )
    parts.append(f'<circle cx="{x0 + 18}" cy="{y0 + 18}" r="3.5" fill="{t["accent_amber"]}"/>')
    parts.append(
        f'<text x="{cx}" y="{cy + 5}" text-anchor="middle" font-family="{MONO_STACK}" '
        f'font-size="14.5" font-weight="600" letter-spacing="1.2" fill="{t["text_primary"]}">MCU · CORE</text>'
    )
    parts.append("</g>")

    # Active protocols from profile.json (drop from end if < 8; never leave orphan brackets)
    active_protocols = profile.get("protocols", [])[:8]
    n_proto = len(active_protocols)
    cycle_dur = max(n_proto, 1) * 1.4

    parts.append('<g id="protocol-frame-tags">')
    for idx, proto_name in enumerate(active_protocols):
        _, side, frac, pin_lbls = PROTOCOL_SLOTS[idx]
        lbl_str = " ".join(pin_lbls)
        tag_w = max(62, len(proto_name) * 9 + 28)
        tag_h = 24

        # Bracket & pin labels geometry
        if side == "top":
            tx = fx0 + fw * frac
            ty = fy0
            bx0, bx1 = tx - 32, tx + 32
            by = y0 - pin_len - 10
            bracket_d = f"M {bx0:.1f} {by + 5} L {bx0:.1f} {by} L {bx1:.1f} {by} L {bx1:.1f} {by + 5}"
            stem_d = f"M {tx:.1f} {by} L {tx:.1f} {ty + tag_h / 2}"
            pin_txt = (
                f'<text x="{tx:.1f}" y="{by - 6}" text-anchor="middle" font-family="{MONO_STACK}" '
                f'font-size="12" font-weight="400" fill="{t["text_muted"]}">{esc(lbl_str)}</text>'
            )
        elif side == "bottom":
            tx = fx0 + fw * frac
            ty = fy1
            bx0, bx1 = tx - 32, tx + 32
            by = y1 + pin_len + 10
            bracket_d = f"M {bx0:.1f} {by - 5} L {bx0:.1f} {by} L {bx1:.1f} {by} L {bx1:.1f} {by - 5}"
            stem_d = f"M {tx:.1f} {by} L {tx:.1f} {ty - tag_h / 2}"
            pin_txt = (
                f'<text x="{tx:.1f}" y="{by + 15}" text-anchor="middle" font-family="{MONO_STACK}" '
                f'font-size="12" font-weight="400" fill="{t["text_muted"]}">{esc(lbl_str)}</text>'
            )
        elif side == "right":
            tx = fx1
            ty = fy0 + fh * frac
            by0, by1 = ty - 24, ty + 24
            bx = x1 + pin_len + 10
            bracket_d = f"M {bx - 5} {by0:.1f} L {bx} {by0:.1f} L {bx} {by1:.1f} L {bx - 5} {by1:.1f}"
            stem_d = f"M {bx} {ty:.1f} L {tx - tag_w / 2:.1f} {ty:.1f}"
            pin_txt = (
                f'<text x="{bx + 6}" y="{ty - 6:.1f}" text-anchor="start" font-family="{MONO_STACK}" '
                f'font-size="12" font-weight="400" fill="{t["text_muted"]}">{esc(pin_lbls[0])}</text>'
                f'<text x="{bx + 6}" y="{ty + 14:.1f}" text-anchor="start" font-family="{MONO_STACK}" '
                f'font-size="12" font-weight="400" fill="{t["text_muted"]}">{esc(pin_lbls[1])}</text>'
            )
        else:  # left
            tx = fx0
            ty = fy0 + fh * frac
            by0, by1 = ty - 24, ty + 24
            bx = x0 - pin_len - 10
            bracket_d = f"M {bx + 5} {by0:.1f} L {bx} {by0:.1f} L {bx} {by1:.1f} L {bx + 5} {by1:.1f}"
            stem_d = f"M {bx} {ty:.1f} L {tx + tag_w / 2:.1f} {ty:.1f}"
            pin_txt = (
                f'<text x="{bx - 6}" y="{ty - 6:.1f}" text-anchor="end" font-family="{MONO_STACK}" '
                f'font-size="12" font-weight="400" fill="{t["text_muted"]}">{esc(pin_lbls[0])}</text>'
                f'<text x="{bx - 6}" y="{ty + 14:.1f}" text-anchor="end" font-family="{MONO_STACK}" '
                f'font-size="12" font-weight="400" fill="{t["text_muted"]}">{esc(pin_lbls[1])}</text>'
            )

        # Bracket + stem + pin labels
        parts.append(f'<path d="{bracket_d}" fill="none" stroke="{hairline}" stroke-width="1"/>')
        parts.append(f'<path d="{stem_d}" fill="none" stroke="{hairline}" stroke-width="1"/>')
        parts.append(pin_txt)

        # Tag pill breaking the frame line
        rx = tx - tag_w / 2
        ry = ty - tag_h / 2
        parts.append(
            f'<rect x="{rx:.1f}" y="{ry:.1f}" width="{tag_w}" height="{tag_h}" rx="12" '
            f'fill="{tag_fill}" stroke="{hairline}" stroke-width="1"/>'
        )
        # 4px accent dot (r=2) cycling clockwise
        t0 = idx / max(n_proto, 1)
        t_mid = (idx + 0.5) / max(n_proto, 1)
        t1 = (idx + 1.0) / max(n_proto, 1)
        if idx == 0:
            kt = f"0;{t_mid:.3f};{t1:.3f};1"
            vals = "1;1;0.25;0.25"
        elif idx == n_proto - 1:
            kt = f"0;{t0:.3f};{t_mid:.3f};1"
            vals = "0.25;0.25;1;0.25"
        else:
            kt = f"0;{t0:.3f};{t_mid:.3f};{t1:.3f};1"
            vals = "0.25;0.25;1;0.25;0.25"
        parts.append(
            f'<circle cx="{rx + 10:.1f}" cy="{ty:.1f}" r="2.2" fill="{accent}" opacity="0.25">'
            f'<animate attributeName="opacity" dur="{cycle_dur:.1f}s" repeatCount="indefinite" '
            f'keyTimes="{kt}" values="{vals}"/>'
            f"</circle>"
        )
        parts.append(
            f'<text x="{rx + 19:.1f}" y="{ty + 4.5:.1f}" font-family="{MONO_STACK}" font-size="12.5" '
            f'font-weight="600" letter-spacing="0.08em" fill="{t["text_primary"]}">{esc(proto_name.upper())}</text>'
        )
    parts.append("</g>")

    # Caption 24px under frame (fy1=368 -> y=396)
    parts.append(
        f'<text x="{cx}" y="396" text-anchor="middle" font-family="{FONT_STACK}" '
        f'font-size="16" font-weight="500" fill="{t["text_secondary"]}">{esc(profile["headline"])}</text>'
    )

    # Square-wave strip 16px under caption (y=416..452), bottom padding 20px -> panel bottom 500
    wave_y = 434
    wave_amp = 9
    step = 24
    pts: list[str] = []
    for k in range(22):
        wx = px0 + 20 + k * step
        y_hi = wave_y - wave_amp
        y_lo = wave_y + wave_amp
        pts.append(f"{wx},{y_lo} {wx},{y_hi} {wx + step // 2},{y_hi} {wx + step // 2},{y_lo}")
    wave_d = "M " + " L ".join(pts)
    parts.append('<g clip-path="url(#wave-clip)">')
    parts.append(
        f'<path d="{wave_d}" fill="none" stroke="{t["accent_green"]}" stroke-width="1.4" opacity="0.65">'
        f'<animateTransform attributeName="transform" type="translate" '
        f'from="0 0" to="-48 0" dur="2.6s" repeatCount="indefinite"/>'
        f"</path>"
    )
    parts.append("</g>")
    parts.append(
        f'<line x1="{px0 + 20}" y1="{wave_y}" x2="{px0 + pw - 20}" y2="{wave_y}" '
        f'stroke="{hairline}" stroke-width="0.8" opacity="0.45"/>'
    )
    parts.append("</g>")
    return "\n".join(parts)


def _build_role_typing(roles: list[str], vx: int, vy: int, t: dict[str, str], theme: str) -> str:
    if not roles:
        return ""
    char_w = 13.2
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
            f'<rect x="{vx}" y="{vy - 20}" width="{full_w:.1f}" height="28">'
            f'<animate attributeName="width" dur="{total_dur:.1f}s" repeatCount="indefinite" '
            f'calcMode="discrete" keyTimes="{";".join(key_times)}" values="{";".join(clip_widths)}"/>'
            f"</rect></clipPath>"
        )
        parts.append(
            f'<text x="{vx}" y="{vy}" font-family="{MONO_STACK}" font-size="22" font-weight="500" '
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
            cursor_x.append(f"{vx + c * char_w + 3:.1f}")
        hold_end = t_start + span * 0.96
        cursor_kt.append(f"{hold_end:.4f}")
        cursor_x.append(f"{vx + n_chars * char_w + 3:.1f}")
    if cursor_kt[-1] != "1.0000":
        cursor_kt.append("1")
        cursor_x.append(f"{vx:.1f}")

    parts.append(
        f'<rect x="{vx + len(roles[0]) * char_w + 3:.1f}" y="{vy - 19}" width="10" height="23" rx="1" fill="{t["accent_green"]}">'
        f'<animate attributeName="x" dur="{total_dur:.1f}s" repeatCount="indefinite" '
        f'calcMode="discrete" keyTimes="{";".join(cursor_kt)}" values="{";".join(cursor_x)}"/>'
        f'<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;0.49;0.5;1" dur="0.9s" repeatCount="indefinite"/>'
        f"</rect>"
    )
    return "\n".join(parts)


def _build_system_info(theme: str, t: dict[str, str], profile: dict) -> str:
    """Render the left SYSTEM.INFO panel (x: 24..708, y: 76..500) with editorial name-to-role ratio."""
    vx = 48
    accent = t["accent_cyan"] if theme == "dark" else t["accent_blue"]
    name_parts = profile["name"].split(" ", 1)
    first_name = name_parts[0]
    last_name = name_parts[1] if len(name_parts) > 1 else ""

    parts: list[str] = ['<g id="system-info">']
    parts.append(
        f'<rect x="24" y="76" width="684" height="424" rx="16" '
        f'fill="{t["panel"]}" fill-opacity="{t["panel_opacity"]}" '
        f'stroke="{t["panel_border"]}" stroke-width="1.2"'
        + (' filter="url(#soft-shadow)"' if theme == "light" else "")
        + "/>"
    )
    parts.append(
        f'<text x="{vx}" y="104" font-family="{FONT_STACK}" font-size="13" '
        f'font-weight="600" letter-spacing="1.5" fill="{t["text_muted"]}">SYSTEM.INFO</text>'
    )
    parts.append(
        f'<text x="{vx}" y="136" font-family="{MONO_STACK}" font-size="15.5" fill="{t["accent_green"]}">'
        f'{esc(profile["host"])}:~$ <tspan fill="{t["text_primary"]}">./profile.sh</tspan></text>'
    )
    parts.append(f'<line x1="{vx}" y1="152" x2="684" y2="152" stroke="{t["panel_border"]}" stroke-width="1" opacity="0.6"/>')

    # Large stacked Name (editorial ratio)
    parts.append(
        f'<text x="{vx}" y="222" font-family="{FONT_STACK}" font-size="64" font-weight="800" '
        f'letter-spacing="-0.03em" fill="{t["text_primary"]}">{esc(first_name)}</text>'
    )
    if last_name:
        parts.append(
            f'<text x="{vx}" y="284" font-family="{FONT_STACK}" font-size="64" font-weight="800" '
            f'letter-spacing="-0.03em" fill="{t["text_primary"]}">{esc(last_name)}'
            f'<tspan fill="{accent}">.</tspan></text>'
        )
        role_y = 336
    else:
        role_y = 278

    # Typed rotating role directly under Name
    parts.append(_build_role_typing(profile["roles_rotating"], vx, role_y, t, theme))

    # Short 2-line description filling the blank space cleanly
    parts.append(
        f'<text x="{vx}" y="{role_y + 40}" font-family="{FONT_STACK}" font-size="16" '
        f'fill="{t["text_secondary"]}">Deterministic firmware, bare-metal drivers, and RTOS-based</text>'
    )
    parts.append(
        f'<text x="{vx}" y="{role_y + 64}" font-family="{FONT_STACK}" font-size="16" '
        f'fill="{t["text_muted"]}">control architectures where software meets hardware.</text>'
    )

    div_y = 446
    parts.append(f'<line x1="{vx}" y1="{div_y}" x2="684" y2="{div_y}" stroke="{t["panel_border"]}" stroke-width="0.8" opacity="0.6"/>')
    parts.append(
        f'<text x="{vx}" y="{div_y + 26}" font-family="{MONO_STACK}" font-size="13" fill="{t["text_muted"]}">'
        f'CORE: {esc(profile["core_platform"])}  ·  ARCH: EMBEDDED / RTOS  ·  STATUS: BUILDING</text>'
    )
    parts.append("</g>")
    return "\n".join(parts)


def render_hero(theme: str, profile: dict) -> str:
    """Render 1180x520 hero SVG for the given theme ('dark' or 'light')."""
    t = THEMES[theme]
    protos = ", ".join(profile.get("protocols", []))
    aria = f"{profile['name']} — {profile['headline']}. Protocols: {protos}."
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
        '<clipPath id="wave-clip"><rect x="744" y="416" width="392" height="36" rx="4"/></clipPath>',
    ]
    if theme == "light":
        defs.append(
            '<filter id="soft-shadow" x="-5%" y="-5%" width="110%" height="110%">'
            '<feDropShadow dx="0" dy="4" stdDeviation="6" flood-color="#0F172A" flood-opacity="0.06"/>'
            "</filter>"
        )
    defs.append("</defs>")

    header = [
        '<g id="header-bar">',
        f'<rect x="24" y="20" width="1132" height="40" rx="12" fill="{t["panel"]}" '
        f'fill-opacity="{t["panel_opacity"]}" stroke="{t["panel_border"]}" stroke-width="1"/>',
        f'<circle cx="46" cy="40" r="4" fill="{t["text_muted"]}" opacity="0.45"/>',
        f'<circle cx="60" cy="40" r="4" fill="{t["text_muted"]}" opacity="0.45"/>',
        f'<circle cx="74" cy="40" r="4" fill="{t["text_muted"]}" opacity="0.45"/>',
        f'<text x="96" y="45" font-family="{FONT_STACK}" font-size="14" font-weight="500" '
        f'fill="{t["text_secondary"]}">{esc(profile["host"])}:~</text>',
        f'<circle cx="1064" cy="40" r="3.5" fill="{t["accent_green"]}"/>',
        f'<text x="1136" y="45" text-anchor="end" font-family="{FONT_STACK}" font-size="13" '
        f'font-weight="500" letter-spacing="1.2" fill="{t["text_muted"]}">ONLINE</text>',
        "</g>",
    ]

    body_parts = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" width="1180" height="520" viewBox="0 0 1180 520" '
        f'role="img" aria-label="{esc(aria)}">',
        f"<title>{esc(profile['name'])} — {esc(profile['headline'])}</title>",
        "\n".join(defs),
        '<rect width="1180" height="520" rx="24" fill="url(#bg-grad)"/>',
        '<rect width="1180" height="520" rx="24" fill="url(#bg-grid)"/>',
        f'<rect x="1" y="1" width="1178" height="518" rx="23" fill="none" stroke="{t["panel_border"]}" stroke-width="1.4"/>',
        "\n".join(header),
        _build_system_info(theme, t, profile),
        _build_pcb_and_mcu(theme, t, profile),
        "</svg>",
    ]
    return "\n".join(body_parts)


def main() -> None:
    profile = load_profile()
    for theme, filename in (("dark", "dark.svg"), ("light", "light.svg")):
        out = ROOT_DIR / filename
        out.write_text(render_hero(theme, profile), encoding="utf-8")
        print(f"Wrote {out} ({out.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
