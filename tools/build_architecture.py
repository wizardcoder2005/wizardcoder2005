"""Build assets/architecture-dark.svg and assets/architecture-light.svg (1180x260)."""

from __future__ import annotations

from svg_common import ASSETS_DIR, FONT_STACK, THEMES, esc, load_profile


def render_architecture(theme: str, profile: dict) -> str:
    """Render the SYSTEM.ARCH reference architecture strip."""
    t = THEMES[theme]
    accent = t["accent_cyan"] if theme == "dark" else t["accent_blue"]
    aria = f"{profile['name']} — System Architecture reference diagram: Sensors, ADC, MCU Core, RTOS Tasks, Peripheral Bus, Actuators."

    blocks = [
        ("SENSORS", "Analog / Digital", 40, 136),
        ("SIGNAL COND.", "Filter · ADC", 216, 152),
        ("MCU CORE", "Firmware · ISR", 408, 144),
        ("RTOS TASKS", "Scheduler · IPC", 592, 148),
        ("PERIPHERAL BUS", "I2C · SPI · UART", 780, 160),
        ("ACTUATORS / COMMS", "PWM · RF · CAN", 980, 160),
    ]

    parts: list[str] = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" width="1180" height="260" viewBox="0 0 1180 260" '
        f'role="img" aria-label="{esc(aria)}">',
        f"<title>{esc(profile['name'])} — SYSTEM.ARCH Reference Architecture</title>",
        "<defs>",
        f'<linearGradient id="arch-bg" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0%" stop-color="{t["bg0"]}"/>'
        f'<stop offset="100%" stop-color="{t["bg2"]}"/>'
        f"</linearGradient>",
        f'<pattern id="arch-grid" width="24" height="24" patternUnits="userSpaceOnUse">'
        f'<path d="M 24 0 L 0 0 0 24" fill="none" stroke="{t["grid_line"]}" '
        f'stroke-width="0.7" stroke-opacity="{t["grid_opacity"]}"/>'
        f"</pattern>",
        f'<marker id="arrow-head" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto">'
        f'<path d="M 0 1 L 8 5 L 0 9 z" fill="{accent}"/>'
        f"</marker>",
        f'<marker id="fb-head" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto">'
        f'<path d="M 0 1 L 8 5 L 0 9 z" fill="{t["accent_amber"]}"/>'
        f"</marker>",
        "</defs>",
        f'<rect width="1180" height="260" rx="20" fill="url(#arch-bg)"/>',
        f'<rect width="1180" height="260" rx="20" fill="url(#arch-grid)"/>',
        f'<rect x="1" y="1" width="1178" height="258" rx="19" fill="none" stroke="{t["panel_border"]}" stroke-width="1.4"/>',
        # Header
        f'<text x="32" y="38" font-family="{FONT_STACK}" font-size="12" font-weight="700" '
        f'letter-spacing="1.6" fill="{t["text_primary"]}">SYSTEM.ARCH</text>',
        f'<text x="156" y="38" font-family="{FONT_STACK}" font-size="11" '
        f'fill="{t["text_muted"]}">· reference architecture</text>',
        f'<text x="1148" y="38" text-anchor="end" font-family="{FONT_STACK}" font-size="10" '
        f'fill="{t["accent_green"]}">[ CLOSED-LOOP PIPELINE ]</text>',
    ]

    # Top feedback arrow: CONTROL LOOP from ACTUATORS/COMMS back to SENSORS
    fb_path = "M 1060 92 L 1060 62 L 108 62 L 108 92"
    parts.append(
        f'<path d="{fb_path}" fill="none" stroke="{t["accent_amber"]}" stroke-width="1.4" '
        f'stroke-dasharray="5 4" marker-end="url(#fb-head)" opacity="0.85"/>'
    )
    parts.append(
        f'<rect x="528" y="52" width="124" height="18" rx="4" fill="{t["bg1"]}" stroke="{t["accent_amber"]}" stroke-width="0.8"/>'
    )
    parts.append(
        f'<text x="590" y="64" text-anchor="middle" font-family="{FONT_STACK}" font-size="10" '
        f'font-weight="600" fill="{t["accent_amber"]}">CONTROL LOOP</text>'
    )
    parts.append(
        f'<circle r="2.8" fill="{t["accent_amber"]}">'
        f'<animateMotion dur="5.5s" repeatCount="indefinite" path="{fb_path}"/>'
        f"</circle>"
    )

    # Blocks and forward connectors
    block_y = 94
    block_h = 72
    total_seq = 9.0  # seconds for left-to-right active highlight cycle

    for i, (title, sub, bx, bw) in enumerate(blocks):
        is_core = title == "MCU CORE"
        stroke = accent if is_core else t["panel_border"]
        sw = "1.6" if is_core else "1.1"
        parts.append("<g>")
        parts.append(
            f'<rect x="{bx}" y="{block_y}" width="{bw}" height="{block_h}" rx="10" '
            f'fill="{t["panel"]}" fill-opacity="{t["panel_opacity"]}" stroke="{stroke}" stroke-width="{sw}"/>'
        )
        # Sequential soft highlight border
        t0 = i / len(blocks)
        t1 = min(1.0, (i + 0.85) / len(blocks))
        parts.append(
            f'<rect x="{bx}" y="{block_y}" width="{bw}" height="{block_h}" rx="10" '
            f'fill="none" stroke="{t["accent_green"]}" stroke-width="1.8" opacity="0">'
            f'<animate attributeName="opacity" dur="{total_seq:.1f}s" repeatCount="indefinite" '
            f'keyTimes="0;{t0:.3f};{(t0+t1)/2:.3f};{t1:.3f};1" values="0;0;0.85;0;0"/>'
            f"</rect>"
        )
        parts.append(
            f'<text x="{bx + bw / 2:.1f}" y="{block_y + 30}" text-anchor="middle" '
            f'font-family="{FONT_STACK}" font-size="11.5" font-weight="700" '
            f'fill="{t["text_primary"]}">{esc(title)}</text>'
        )
        parts.append(
            f'<text x="{bx + bw / 2:.1f}" y="{block_y + 50}" text-anchor="middle" '
            f'font-family="{FONT_STACK}" font-size="10" fill="{t["text_muted"]}">{esc(sub)}</text>'
        )
        parts.append("</g>")

        # Connector to next block
        if i < len(blocks) - 1:
            next_bx = blocks[i + 1][2]
            x_start = bx + bw + 2
            x_end = next_bx - 4
            cy = block_y + block_h // 2
            conn_path = f"M {x_start} {cy} L {x_end} {cy}"
            parts.append(
                f'<path d="{conn_path}" fill="none" stroke="{accent}" stroke-width="1.4" '
                f'marker-end="url(#arrow-head)" opacity="0.8"/>'
            )
            parts.append(
                f'<circle r="2.6" fill="{t["accent_green"]}">'
                f'<animateMotion dur="1.8s" begin="{i * 0.35:.2f}s" repeatCount="indefinite" path="{conn_path}"/>'
                f"</circle>"
            )

    # Bottom POWER rail + Regulator block
    rail_y = 212
    parts.append(
        f'<line x1="40" y1="{rail_y}" x2="1140" y2="{rail_y}" stroke="{t["accent_amber"]}" '
        f'stroke-width="1.4" stroke-opacity="0.65"/>'
    )
    parts.append(
        f'<rect x="424" y="{rail_y - 14}" width="112" height="28" rx="6" '
        f'fill="{t["panel"]}" stroke="{t["accent_amber"]}" stroke-width="1.2"/>'
    )
    parts.append(
        f'<text x="480" y="{rail_y + 4}" text-anchor="middle" font-family="{FONT_STACK}" '
        f'font-size="10" font-weight="700" fill="{t["accent_amber"]}">REGULATOR</text>'
    )
    parts.append(
        f'<text x="40" y="{rail_y + 22}" font-family="{FONT_STACK}" font-size="10" '
        f'font-weight="600" fill="{t["text_muted"]}">POWER RAIL  ·  DECOUPLING  ·  BROWN-OUT</text>'
    )
    # Taps from power rail up to blocks
    for _, _, bx, bw in blocks:
        tx = bx + bw / 2
        parts.append(
            f'<line x1="{tx:.1f}" y1="{rail_y}" x2="{tx:.1f}" y2="{block_y + block_h}" '
            f'stroke="{t["accent_amber"]}" stroke-width="0.9" stroke-dasharray="2 3" opacity="0.5"/>'
        )

    parts.append("</svg>")
    return "\n".join(parts)


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    profile = load_profile()
    for theme in ("dark", "light"):
        out = ASSETS_DIR / f"architecture-{theme}.svg"
        out.write_text(render_architecture(theme, profile), encoding="utf-8")
        print(f"Wrote {out} ({out.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
