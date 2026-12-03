"""Build assets/bench-dark.svg and assets/bench-light.svg (1180x240)."""

from __future__ import annotations

from logos import render_icon_only
from svg_common import ASSETS_DIR, FONT_STACK, THEMES, esc, load_profile


def _pin_row(x0: float, y0: float, count: int, dx: float, dy: float, color: str) -> str:
    """Render a row of header pins."""
    dots = []
    for i in range(count):
        px = x0 + i * dx
        py = y0 + i * dy
        dots.append(f'<rect x="{px:.1f}" y="{py:.1f}" width="4" height="4" rx="0.8" fill="{color}"/>')
    return "\n".join(dots)


def _led(cx: float, cy: float, color: str, dur: str) -> str:
    return (
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="3.2" fill="{color}">'
        f'<animate attributeName="opacity" values="1;0.2;1" dur="{dur}" repeatCount="indefinite"/>'
        f"</circle>"
    )


def render_bench(theme: str, profile: dict) -> str:
    """Render top-down generic stylised development boards."""
    t = THEMES[theme]
    accent = t["accent_cyan"] if theme == "dark" else t["accent_blue"]
    pin_col = t["accent_amber"]
    show_fpga = profile.get("show_fpga_board", True)

    aria = f"{profile['name']} — Hardware bench boards: STM32, ESP32, Arduino, Raspberry Pi" + (
        ", FPGA" if show_fpga else ""
    )

    parts: list[str] = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" width="1180" height="240" viewBox="0 0 1180 240" '
        f'role="img" aria-label="{esc(aria)}">',
        f"<title>{esc(profile['name'])} — Hardware Bench Strip</title>",
        "<defs>",
        f'<linearGradient id="bench-bg" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0%" stop-color="{t["bg0"]}"/>'
        f'<stop offset="100%" stop-color="{t["bg2"]}"/>'
        f"</linearGradient>",
        f'<pattern id="bench-grid" width="24" height="24" patternUnits="userSpaceOnUse">'
        f'<path d="M 24 0 L 0 0 0 24" fill="none" stroke="{t["grid_line"]}" '
        f'stroke-width="0.7" stroke-opacity="{t["grid_opacity"]}"/>'
        f"</pattern>",
        "</defs>",
        f'<rect width="1180" height="240" rx="20" fill="url(#bench-bg)"/>',
        f'<rect width="1180" height="240" rx="20" fill="url(#bench-grid)"/>',
        f'<rect x="1" y="1" width="1178" height="238" rx="19" fill="none" stroke="{t["panel_border"]}" stroke-width="1.4"/>',
        f'<text x="32" y="34" font-family="{FONT_STACK}" font-size="12" font-weight="700" '
        f'letter-spacing="1.6" fill="{t["text_primary"]}">WORKBENCH.BOARDS</text>',
        f'<text x="1148" y="34" text-anchor="end" font-family="{FONT_STACK}" font-size="11" '
        f'fill="{t["text_muted"]}">GENERIC TOP-DOWN SILHOUETTES</text>',
    ]

    # Signal trace connecting neighbouring boards
    bus_path = "M 224 124 L 268 124 M 404 124 L 448 124 M 628 124 L 672 124" + (
        " M 884 124 L 932 124" if show_fpga else ""
    )
    parts.append(
        f'<path d="{bus_path}" fill="none" stroke="{accent}" stroke-width="1.4" stroke-dasharray="3 3" opacity="0.55"/>'
    )
    full_bus = "M 130 124 L 1040 124" if show_fpga else "M 130 124 L 820 124"
    parts.append(
        f'<circle r="2.8" fill="{t["accent_green"]}" opacity="0.9">'
        f'<animateMotion dur="4.2s" repeatCount="indefinite" path="{full_bus}"/>'
        f"</circle>"
    )

    # 1. STM32 (largest board: x=40..224, y=54..192 -> 184x138)
    parts.append('<g id="board-stm32">')
    parts.append(
        f'<rect x="40" y="54" width="184" height="138" rx="8" fill="{t["board_pcb"]}" '
        f'stroke="{accent}" stroke-width="1.5"/>'
    )
    # Two header rows (top & bottom)
    parts.append(_pin_row(56, 62, 16, 10, 0, pin_col))
    parts.append(_pin_row(56, 180, 16, 10, 0, pin_col))
    # MCU square with pin ring
    parts.append(
        f'<rect x="108" y="98" width="48" height="48" rx="4" fill="{t["chip_body"]}" '
        f'stroke="{accent}" stroke-width="1.2"/>'
    )
    parts.append(render_icon_only("stm32", 118, 108, 28, theme, t))
    parts.append(_pin_row(112, 92, 5, 9, 0, t["chip_pin"]))
    parts.append(_pin_row(112, 148, 5, 9, 0, t["chip_pin"]))
    parts.append(_pin_row(102, 102, 5, 0, 9, t["chip_pin"]))
    parts.append(_pin_row(158, 102, 5, 0, 9, t["chip_pin"]))
    # Crystal + SWD header + User LED
    parts.append(f'<rect x="70" y="112" width="18" height="10" rx="2" fill="{t["chip_pin"]}" opacity="0.8"/>')
    parts.append(_pin_row(180, 102, 4, 0, 10, pin_col))
    parts.append(_led(204, 84, t["accent_green"], "2.2s"))
    parts.append(
        f'<text x="132" y="214" text-anchor="middle" font-family="{FONT_STACK}" '
        f'font-size="11.5" font-weight="700" fill="{accent}">STM32</text>'
    )
    parts.append("</g>")

    # 2. ESP32 (x=268..404, y=64..182 -> 136x118)
    parts.append('<g id="board-esp32">')
    parts.append(
        f'<rect x="268" y="64" width="136" height="118" rx="7" fill="{t["board_pcb"]}" '
        f'stroke="{t["board_stroke"]}" stroke-width="1.2"/>'
    )
    # Two header rows
    parts.append(_pin_row(276, 72, 12, 10, 0, pin_col))
    parts.append(_pin_row(276, 170, 12, 10, 0, pin_col))
    # RF shield + meander antenna
    parts.append(
        f'<rect x="292" y="94" width="52" height="58" rx="3" fill="{t["chip_body"]}" '
        f'stroke="{t["chip_pin"]}" stroke-width="1"/>'
    )
    parts.append(render_icon_only("esp32", 304, 109, 28, theme, t))
    parts.append(
        f'<path d="M 352 104 L 368 104 L 368 112 L 356 112 L 356 120 L 368 120 L 368 128 L 356 128 L 356 136 L 368 136" '
        f'fill="none" stroke="{t["accent_amber"]}" stroke-width="1.4"/>'
    )
    # USB port + 2 buttons + LED
    parts.append(f'<rect x="264" y="110" width="12" height="26" rx="2" fill="{t["chip_pin"]}"/>')
    parts.append(f'<rect x="378" y="96" width="12" height="12" rx="2" fill="{t["chip_bevel"]}" stroke="{t["chip_pin"]}"/>')
    parts.append(f'<rect x="378" y="138" width="12" height="12" rx="2" fill="{t["chip_bevel"]}" stroke="{t["chip_pin"]}"/>')
    parts.append(_led(386, 123, accent, "2.9s"))
    parts.append(
        f'<text x="336" y="214" text-anchor="middle" font-family="{FONT_STACK}" '
        f'font-size="11.5" font-weight="600" fill="{t["text_primary"]}">ESP32</text>'
    )
    parts.append("</g>")

    # 3. ARDUINO (x=448..628, y=62..184 -> 180x122)
    parts.append('<g id="board-arduino">')
    parts.append(
        f'<rect x="448" y="62" width="180" height="122" rx="6" fill="{t["board_pcb_alt"]}" '
        f'stroke="{t["board_stroke"]}" stroke-width="1.2"/>'
    )
    # USB block + Barrel jack
    parts.append(f'<rect x="444" y="76" width="22" height="26" rx="2" fill="{t["chip_pin"]}"/>')
    parts.append(f'<rect x="444" y="144" width="24" height="24" rx="2" fill="{t["chip_body"]}" stroke="{t["chip_pin"]}"/>')
    # Header rows
    parts.append(_pin_row(484, 70, 13, 10, 0, pin_col))
    parts.append(_pin_row(494, 172, 12, 10, 0, pin_col))
    # DIP-style chip
    parts.append(
        f'<rect x="510" y="112" width="84" height="24" rx="2" fill="{t["chip_body"]}" '
        f'stroke="{t["chip_pin"]}" stroke-width="1"/>'
    )
    parts.append(render_icon_only("arduino", 540, 112, 24, theme, t))
    parts.append(_led(608, 124, t["accent_amber"], "3.5s"))
    parts.append(
        f'<text x="538" y="214" text-anchor="middle" font-family="{FONT_STACK}" '
        f'font-size="11.5" font-weight="600" fill="{t["text_primary"]}">ARDUINO</text>'
    )
    parts.append("</g>")

    # 4. RASPBERRY PI (x=672..884, y=58..188 -> 212x130)
    parts.append('<g id="board-rpi">')
    parts.append(
        f'<rect x="672" y="58" width="212" height="130" rx="8" fill="{t["board_pcb_alt"]}" '
        f'stroke="{t["board_stroke"]}" stroke-width="1.2"/>'
    )
    # 2x20 GPIO header
    parts.append(_pin_row(684, 66, 20, 8, 0, pin_col))
    parts.append(_pin_row(684, 73, 20, 8, 0, pin_col))
    # SoC square
    parts.append(
        f'<rect x="732" y="106" width="44" height="44" rx="3" fill="{t["chip_body"]}" '
        f'stroke="{accent}" stroke-width="1.1"/>'
    )
    parts.append(render_icon_only("raspberry pi", 740, 114, 28, theme, t))
    # USB / Ethernet blocks on right edge
    parts.append(f'<rect x="852" y="68" width="36" height="32" rx="2" fill="{t["chip_pin"]}" opacity="0.85"/>')
    parts.append(f'<rect x="852" y="108" width="36" height="32" rx="2" fill="{t["chip_pin"]}" opacity="0.85"/>')
    parts.append(f'<rect x="852" y="148" width="36" height="30" rx="2" fill="{t["chip_pin"]}" opacity="0.85"/>')
    # Activity LED
    parts.append(_led(694, 168, t["accent_green"], "1.7s"))
    parts.append(
        f'<text x="778" y="214" text-anchor="middle" font-family="{FONT_STACK}" '
        f'font-size="11.5" font-weight="600" fill="{t["text_primary"]}">RASPBERRY PI</text>'
    )
    parts.append("</g>")

    # 5. FPGA (if show_fpga_board: x=932..1140, y=58..188 -> 208x130)
    if show_fpga:
        parts.append('<g id="board-fpga">')
        parts.append(
            f'<rect x="932" y="58" width="208" height="130" rx="8" fill="{t["board_pcb"]}" '
            f'stroke="{t["board_stroke"]}" stroke-width="1.2"/>'
        )
        # I/O header ring
        parts.append(_pin_row(956, 66, 16, 10, 0, pin_col))
        parts.append(_pin_row(956, 176, 16, 10, 0, pin_col))
        parts.append(_pin_row(940, 82, 8, 0, 11, pin_col))
        # Large BGA-style square
        parts.append(
            f'<rect x="1002" y="92" width="64" height="64" rx="4" fill="{t["chip_body"]}" '
            f'stroke="{t["accent_violet"]}" stroke-width="1.3"/>'
        )
        parts.append(
            f'<rect x="1014" y="104" width="40" height="40" rx="2" fill="none" '
            f'stroke="{t["chip_bevel"]}" stroke-width="1"/>'
        )
        parts.append(render_icon_only("fpga", 1020, 110, 28, theme, t))
        # JTAG header
        parts.append(_pin_row(1118, 84, 5, 0, 10, pin_col))
        # Row of LEDs
        for k, dur in enumerate(("1.9s", "2.5s", "3.1s", "2.1s")):
            parts.append(_led(1086 + k * 11, 164, t["accent_green"] if k % 2 == 0 else accent, dur))
        parts.append(
            f'<text x="1036" y="214" text-anchor="middle" font-family="{FONT_STACK}" '
            f'font-size="11.5" font-weight="600" fill="{t["text_primary"]}">FPGA</text>'
        )
        parts.append("</g>")

    parts.append("</svg>")
    return "\n".join(parts)


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    profile = load_profile()
    for theme in ("dark", "light"):
        out = ASSETS_DIR / f"bench-{theme}.svg"
        out.write_text(render_bench(theme, profile), encoding="utf-8")
        print(f"Wrote {out} ({out.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
