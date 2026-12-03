"""Shared utilities, profile filtering, and theme tokens for SVG builders."""

from __future__ import annotations

import html
import json
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"
ASSETS_DIR = ROOT_DIR / "assets"

FONT_STACK = "'Inter', 'SF Pro Text', 'Segoe UI', system-ui, -apple-system, sans-serif"


def esc(text: Any) -> str:
    """Escape text for safe XML/SVG embedding."""
    return html.escape(str(text), quote=True)


def is_valid_value(value: Any) -> bool:
    """Return True if value is non-empty and does not contain [EDIT]."""
    if value is None:
        return False
    if isinstance(value, str):
        s = value.strip()
        return bool(s) and "[EDIT" not in s.upper()
    if isinstance(value, dict):
        return any(is_valid_value(v) for v in value.values())
    if isinstance(value, list):
        return any(is_valid_value(v) for v in value)
    return True


def load_profile() -> dict[str, Any]:
    """Load and sanitize profile.json, omitting any [EDIT] or empty fields."""
    raw = json.loads((DATA_DIR / "profile.json").read_text(encoding="utf-8"))

    tools = [t.strip() for t in raw.get("tools", []) if is_valid_value(t)]
    equipment = [e.strip() for e in raw.get("equipment", []) if is_valid_value(e)]
    platforms = [p.strip() for p in raw.get("platforms", []) if is_valid_value(p)]
    languages = [l.strip() for l in raw.get("languages", []) if is_valid_value(l)]
    roles = [r.strip() for r in raw.get("roles_rotating", []) if is_valid_value(r)]

    projects = []
    for proj in raw.get("projects", []):
        if isinstance(proj, dict) and is_valid_value(proj.get("name")):
            projects.append(
                {
                    "name": proj.get("name", "").strip(),
                    "desc": proj.get("desc", "").strip() if is_valid_value(proj.get("desc")) else "",
                    "url": proj.get("url", "").strip() if is_valid_value(proj.get("url")) else "",
                }
            )

    raw_links = raw.get("links", {})
    links: dict[str, str] = {}
    if isinstance(raw_links, dict):
        for k in ("github", "linkedin", "email"):
            v = raw_links.get(k, "")
            if is_valid_value(v):
                links[k] = v.strip()

    gh_user = raw.get("github_username", "")
    github_username = gh_user.strip() if is_valid_value(gh_user) else ""

    protocols = [p.strip() for p in raw.get("protocols", []) if is_valid_value(p)]

    return {
        "name": raw.get("name", "").strip() if is_valid_value(raw.get("name")) else "",
        "host": raw.get("host", "bench").strip() if is_valid_value(raw.get("host")) else "bench",
        "headline": raw.get("headline", "").strip() if is_valid_value(raw.get("headline")) else "",
        "roles_rotating": roles,
        "focus": raw.get("focus", "").strip() if is_valid_value(raw.get("focus")) else "",
        "platforms": platforms,
        "core_platform": raw.get("core_platform", "").strip() if is_valid_value(raw.get("core_platform")) else "",
        "languages": languages,
        "tools": tools,
        "equipment": equipment,
        "projects": projects,
        "links": links,
        "github_username": github_username,
        "show_fpga_board": bool(raw.get("show_fpga_board", True)),
        "protocols": protocols,
    }


THEMES: dict[str, dict[str, str]] = {
    "dark": {
        "bg0": "#030712",
        "bg1": "#07111F",
        "bg2": "#0B1220",
        "panel": "#0F172A",
        "panel_opacity": "0.22",
        "panel_border": "#1E293B",
        "panel_glow_border": "#22D3EE",
        "grid_line": "#1E293B",
        "grid_opacity": "0.18",
        "text_primary": "#F8FAFC",
        "text_secondary": "#CBD5E1",
        "text_muted": "#94A3B8",
        "accent_cyan": "#22D3EE",
        "accent_green": "#10B981",
        "accent_amber": "#F59E0B",
        "accent_violet": "#7C3AED",
        "pcb_copper": "#22D3EE",
        "pcb_via": "#F59E0B",
        "chip_body": "#0B1220",
        "chip_bevel": "#1E293B",
        "chip_pin": "#94A3B8",
        "pill_bg": "#0F172A",
        "pill_border": "#334155",
        "core_pill_bg": "#083344",
        "core_pill_border": "#22D3EE",
        "board_pcb": "#0B192C",
        "board_pcb_alt": "#0F2922",
        "board_stroke": "#334155",
        "scope_screen": "#041210",
        "scope_grid": "#0F3D34",
        "scope_trace": "#10B981",
        "scope_ref": "#22D3EE",
        "scope_logic": "#22D3EE",
        "scope_logic_dim": "#0F293A",
        "bezel": "#0B1220",
        "bezel_border": "#1E293B",
        "scanline_opacity": "0.06",
    },
    "light": {
        "bg0": "#FFFFFF",
        "bg1": "#F8FAFC",
        "bg2": "#EEF6FF",
        "panel": "#FFFFFF",
        "panel_opacity": "0.70",
        "panel_border": "#E2E8F0",
        "panel_glow_border": "#2563EB",
        "grid_line": "#E2E8F0",
        "grid_opacity": "0.35",
        "text_primary": "#0F172A",
        "text_secondary": "#334155",
        "text_muted": "#475569",
        "accent_cyan": "#06B6D4",
        "accent_blue": "#2563EB",
        "accent_green": "#059669",
        "accent_amber": "#D97706",
        "accent_violet": "#6D28D9",
        "pcb_copper": "#2563EB",
        "pcb_via": "#D97706",
        "chip_body": "#F8FAFC",
        "chip_bevel": "#CBD5E1",
        "chip_pin": "#475569",
        "pill_bg": "#F8FAFC",
        "pill_border": "#CBD5E1",
        "core_pill_bg": "#EFF6FF",
        "core_pill_border": "#2563EB",
        "board_pcb": "#F1F5F9",
        "board_pcb_alt": "#ECFDF5",
        "board_stroke": "#94A3B8",
        "scope_screen": "#F0FDF9",
        "scope_grid": "#CCFBF1",
        "scope_trace": "#0F766E",
        "scope_ref": "#2563EB",
        "scope_logic": "#2563EB",
        "scope_logic_dim": "#E2E8F0",
        "bezel": "#F1F5F9",
        "bezel_border": "#CBD5E1",
        "scanline_opacity": "0.0",
    },
}
