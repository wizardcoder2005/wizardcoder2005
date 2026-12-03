"""Pure self-contained SVG vector logos for platforms and languages (no <text>, no external assets)."""

from __future__ import annotations


def render_logo_badge(
    name: str,
    x: float,
    y: float,
    size: int,
    theme: str,
    t: dict[str, str],
    is_core: bool = False,
) -> str:
    """Render a square/rounded icon badge containing only a vector logo (no words)."""
    key = name.strip().lower()
    accent = t["accent_cyan"] if theme == "dark" else t["accent_blue"]
    bg = t["core_pill_bg"] if is_core else t["pill_bg"]
    border = t["core_pill_border"] if is_core else t["pill_border"]
    stroke_w = "1.5" if is_core else "1.0"

    # Normalized 24x24 icon coordinate space scaled into (size - 12) inside badge
    pad = 7
    scale = (size - 2 * pad) / 24.0
    tx = x + pad
    ty = y + pad

    icon = _get_icon_paths(key, theme, t, accent)
    return (
        f'<g><title>{name}</title>'
        f'<rect x="{x:.1f}" y="{y:.1f}" width="{size}" height="{size}" rx="9" '
        f'fill="{bg}" stroke="{border}" stroke-width="{stroke_w}"/>'
        f'<g transform="translate({tx:.1f},{ty:.1f}) scale({scale:.3f})">{icon}</g>'
        f"</g>"
    )


def render_icon_only(
    name: str,
    x: float,
    y: float,
    size: int,
    theme: str,
    t: dict[str, str],
) -> str:
    """Render just the vector logo (no outer badge rect), scaled to size x size."""
    key = name.strip().lower()
    accent = t["accent_cyan"] if theme == "dark" else t["accent_blue"]
    scale = size / 24.0
    icon = _get_icon_paths(key, theme, t, accent)
    return f'<g transform="translate({x:.1f},{y:.1f}) scale({scale:.3f})">{icon}</g>'


def _get_icon_paths(key: str, theme: str, t: dict[str, str], accent: str) -> str:
    green = t["accent_green"]
    amber = t["accent_amber"]
    violet = t["accent_violet"]
    fg = t["text_primary"]

    if key == "stm32":
        # Blue circle with white butterfly silhouette (STM32 reference)
        return (
            '<circle cx="12" cy="12" r="10.5" fill="#38B6E8"/>'
            '<path d="M12 8.2 C11.3 6.8 9.2 5.0 6.2 5.4 C4.2 5.7 3.8 7.8 4.8 9.8 '
            'C5.6 11.4 7.8 12.2 10.2 12.2 C7.8 12.8 6.4 14.4 6.8 16.4 '
            'C7.2 18.2 9.4 18.4 11.0 16.4 C11.5 15.8 11.8 14.8 12 13.8 '
            'C12.2 14.8 12.5 15.8 13.0 16.4 C14.6 18.4 16.8 18.2 17.2 16.4 '
            'C17.6 14.4 16.2 12.8 13.8 12.2 C16.2 12.2 18.4 11.4 19.2 9.8 '
            'C20.2 7.8 19.8 5.7 17.8 5.4 C14.8 5.0 12.7 6.8 12 8.2 Z" fill="#FFFFFF"/>'
            '<rect x="11.4" y="8.5" width="1.2" height="6.8" rx="0.6" fill="#38B6E8"/>'
        )

    if key == "esp32":
        # Crimson-red rounded square with white Espressif signal arcs + dot
        return (
            '<rect x="2" y="2" width="20" height="20" rx="4.5" fill="#C62818"/>'
            '<circle cx="7.8" cy="15.2" r="1.5" fill="#FFFFFF"/>'
            '<path d="M6.4 11.8 A4.8 4.8 0 0 1 11.2 16.6" fill="none" stroke="#FFFFFF" stroke-width="1.9" stroke-linecap="round"/>'
            '<path d="M6.4 8.2 A8.4 8.4 0 0 1 14.8 16.6" fill="none" stroke="#FFFFFF" stroke-width="1.9" stroke-linecap="round"/>'
            '<path d="M8.6 5.2 A11.2 11.2 0 0 1 17.8 14.4" fill="none" stroke="#FFFFFF" stroke-width="1.8" stroke-linecap="round"/>'
            '<path d="M5.2 6.4 A9.2 9.2 0 0 0 15.8 18.4" fill="none" stroke="#FFFFFF" stroke-width="0.9" stroke-linecap="round" opacity="0.9"/>'
        )

    if key == "raspberry pi":
        # Geometric berry + 2-leaf crown
        berry_col = "#E11D48" if theme == "light" else "#F43F5E"
        return (
            f'<path d="M12 6 C9.5 3.5 7 4 6.5 5.5 C8.5 6.5 10.5 6.8 12 6 Z" fill="{green}"/>'
            f'<path d="M12 6 C14.5 3.5 17 4 17.5 5.5 C15.5 6.5 13.5 6.8 12 6 Z" fill="{green}"/>'
            f'<path d="M12 7.2 L17.2 10.2 L16.2 17.5 L12 20.8 L7.8 17.5 L6.8 10.2 Z" '
            f'fill="{berry_col}" fill-opacity="0.25" stroke="{berry_col}" stroke-width="1.6" stroke-linejoin="round"/>'
            f'<circle cx="10" cy="12" r="1.3" fill="{berry_col}"/>'
            f'<circle cx="14" cy="12" r="1.3" fill="{berry_col}"/>'
            f'<circle cx="12" cy="15.6" r="1.3" fill="{berry_col}"/>'
        )

    if key == "arduino":
        # Classic infinity loop with - and +
        teal = "#0D9488" if theme == "light" else "#14B8A6"
        return (
            f'<path d="M7.5 8.5 C4.5 8.5 3 10.5 3 12 C3 13.5 4.5 15.5 7.5 15.5 '
            f'C10 15.5 11.2 13.5 12 12 C12.8 10.5 14 8.5 16.5 8.5 '
            f'C19.5 8.5 21 10.5 21 12 C21 13.5 19.5 15.5 16.5 15.5 '
            f'C14 15.5 12.8 13.5 12 12 C11.2 10.5 10 8.5 7.5 8.5 Z" '
            f'fill="none" stroke="{teal}" stroke-width="2.1"/>'
            f'<path d="M6.2 12 H8.8" stroke="{fg}" stroke-width="1.5" stroke-linecap="round"/>'
            f'<path d="M15.2 12 H17.8 M16.5 10.7 V13.3" stroke="{fg}" stroke-width="1.5" stroke-linecap="round"/>'
        )

    if key == "c":
        # Hexagon badge with geometric C arc
        c_col = "#2563EB" if theme == "light" else "#38BDF8"
        return (
            f'<polygon points="12,2 20.5,7 20.5,17 12,22 3.5,17 3.5,7" '
            f'fill="{c_col}" fill-opacity="0.2" stroke="{c_col}" stroke-width="1.6"/>'
            f'<path d="M15.6 9.4 A4.6 4.6 0 1 0 15.6 14.6" fill="none" stroke="{fg}" stroke-width="2.4" stroke-linecap="round"/>'
        )

    if key == "c++":
        # Hexagon badge with geometric C and ++
        cpp_col = "#1D4ED8" if theme == "light" else "#60A5FA"
        return (
            f'<polygon points="12,2 20.5,7 20.5,17 12,22 3.5,17 3.5,7" '
            f'fill="{cpp_col}" fill-opacity="0.2" stroke="{cpp_col}" stroke-width="1.6"/>'
            f'<path d="M12.5 9.6 A3.8 3.8 0 1 0 12.5 14.4" fill="none" stroke="{fg}" stroke-width="2.2" stroke-linecap="round"/>'
            f'<path d="M14.2 12 H16.6 M15.4 10.8 V13.2 M17.4 12 H19.8 M18.6 10.8 V13.2" '
            f'stroke="{accent}" stroke-width="1.4" stroke-linecap="round"/>'
        )

    if key == "assembly":
        # Low-level register/opcode bit-block icon
        return (
            f'<rect x="3.5" y="5" width="17" height="14" rx="2" fill="none" stroke="{amber}" stroke-width="1.6"/>'
            f'<path d="M7 9.5 H11 M13 9.5 H17 M7 14.5 H9.5 M11.5 14.5 H17" '
            f'stroke="{fg}" stroke-width="1.8" stroke-linecap="round"/>'
            f'<circle cx="6" cy="5" r="1" fill="{amber}"/>'
            f'<circle cx="18" cy="19" r="1" fill="{amber}"/>'
        )

    if key == "python":
        # Intertwined dual-snake mark
        py_blue = "#2563EB" if theme == "light" else "#38BDF8"
        py_gold = "#D97706" if theme == "light" else "#FBBF24"
        return (
            f'<path d="M12 3 C8.5 3 8.5 4.8 8.5 6.8 V8.8 H12.2 V9.6 H6.8 C4.6 9.6 3.5 11.1 3.5 13.4 '
            f'C3.5 15.7 4.5 17 6.5 17 H8.2 V14.6 C8.2 12.7 9.6 11.4 11.8 11.4 H15.2 '
            f'C16.6 11.4 17.5 10.4 17.5 9 V6.8 C17.5 4.8 16 3 12 3 Z" fill="{py_blue}"/>'
            f'<circle cx="10.2" cy="5.6" r="0.9" fill="#FFFFFF"/>'
            f'<path d="M12 21 C15.5 21 15.5 19.2 15.5 17.2 V15.2 H11.8 V14.4 H17.2 '
            f'C19.4 14.4 20.5 12.9 20.5 10.6 C20.5 8.3 19.5 7 17.5 7 H15.8 V9.4 '
            f'C15.8 11.3 14.4 12.6 12.2 12.6 H8.8 C7.4 12.6 6.5 13.6 6.5 15 V17.2 '
            f'C6.5 19.2 8 21 12 21 Z" fill="{py_gold}"/>'
            f'<circle cx="13.8" cy="18.4" r="0.9" fill="#FFFFFF"/>'
        )

    if key == "matlab":
        # Iconic L-shaped membrane / surface wave polygon
        return (
            f'<path d="M3 15 L8.5 12 L13.5 5.5 L21 15.5 L15.5 18.5 L11.5 15.5 L7.5 17.5 Z" '
            f'fill="{amber}" fill-opacity="0.35" stroke="{amber}" stroke-width="1.6" stroke-linejoin="round"/>'
            f'<path d="M8.5 12 L13.5 5.5 L15.5 18.5" fill="none" stroke="{fg}" stroke-width="1.1" opacity="0.75"/>'
        )

    if key == "verilog":
        # Digital logic AND/XOR gate + timing waveform
        return (
            f'<path d="M4 8 H7 M4 16 H7 M17 12 H21" stroke="{fg}" stroke-width="1.6" stroke-linecap="round"/>'
            f'<path d="M7 6 H12 A6 6 0 0 1 12 18 H7 Z" fill="{violet}" fill-opacity="0.28" stroke="{violet}" stroke-width="1.6"/>'
            f'<path d="M9 12 H11 V10 H13 V14 H15 V12" fill="none" stroke="{green}" stroke-width="1.3"/>'
        )

    if key == "kicad":
        # Blue square with dark navy border, white geometric Ki, and orange top-right dot
        return (
            '<rect x="2.5" y="3.5" width="17.5" height="17.5" rx="2" fill="#2B4C9B" stroke="#192B59" stroke-width="1.6"/>'
            '<path d="M5.5 6.8 H8.2 V17.6 H5.5 Z M8.2 12.2 L12.8 6.8 H15.8 L10.8 12.2 L16.0 17.6 H12.8 Z" fill="#FFFFFF"/>'
            '<rect x="15.8" y="10.4" width="2.4" height="7.2" fill="#FFFFFF"/>'
            '<circle cx="18.2" cy="4.8" r="2.6" fill="#FF6B00"/>'
        )

    if key == "ltspice":
        # Light rounded square with crimson-burgundy Linear Technology LT swoosh
        return (
            '<rect x="2" y="2" width="20" height="20" rx="4" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="0.8"/>'
            '<path d="M3.5 18.2 C6.2 16.2 7.2 12.2 8.2 9.4 C9.0 7.2 10.2 6.0 11.4 6.0 '
            'C10.2 8.8 9.2 12.4 8.6 15.8 L13.2 15.8 L12.4 18.2 Z" fill="#9E0B22"/>'
            '<path d="M11.8 6.0 L20.5 6.0 L18.4 8.4 L16.2 8.4 '
            'C15.6 11.6 14.8 15.4 12.8 18.2 L10.4 18.2 '
            'C12.2 15.4 13.0 11.6 13.4 8.4 L11.0 8.4 Z" fill="#9E0B22"/>'
        )

    if key == "fpga":
        # FPGA configurable logic block (CLB) 2x2 fabric matrix
        return (
            f'<rect x="4" y="4" width="6.5" height="6.5" rx="1.2" fill="{violet}" fill-opacity="0.35" stroke="{violet}" stroke-width="1.4"/>'
            f'<rect x="13.5" y="4" width="6.5" height="6.5" rx="1.2" fill="{accent}" fill-opacity="0.25" stroke="{accent}" stroke-width="1.4"/>'
            f'<rect x="4" y="13.5" width="6.5" height="6.5" rx="1.2" fill="{accent}" fill-opacity="0.25" stroke="{accent}" stroke-width="1.4"/>'
            f'<rect x="13.5" y="13.5" width="6.5" height="6.5" rx="1.2" fill="{green}" fill-opacity="0.3" stroke="{green}" stroke-width="1.4"/>'
            f'<path d="M10.5 7.2 H13.5 M10.5 16.8 H13.5 M7.2 10.5 V13.5 M16.8 10.5 V13.5" stroke="{fg}" stroke-width="1.2"/>'
        )

    # Generic fallback vector chip
    return (
        f'<rect x="5" y="5" width="14" height="14" rx="3" fill="none" stroke="{accent}" stroke-width="1.6"/>'
        f'<circle cx="12" cy="12" r="3" fill="{accent}"/>'
    )
