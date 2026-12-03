"""Validate all generated SVGs and README.md against strict security, XML, accessibility, and size rules."""

from __future__ import annotations

import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from svg_common import ASSETS_DIR, DATA_DIR, ROOT_DIR, load_profile

FONT_SIZE_RE = re.compile(r'font-size\s*=\s*["\']([0-9]+(?:\.[0-9]+)?)["\']')

SVG_TARGETS: list[tuple[Path, int]] = [
    (ROOT_DIR / "dark.svg", 200 * 1024),
    (ROOT_DIR / "light.svg", 200 * 1024),
    (ASSETS_DIR / "projects-dark.svg", 150 * 1024),
    (ASSETS_DIR / "projects-light.svg", 150 * 1024),
    (ASSETS_DIR / "stack-dark.svg", 150 * 1024),
    (ASSETS_DIR / "stack-light.svg", 150 * 1024),
    (ASSETS_DIR / "scope-dark.svg", 150 * 1024),
    (ASSETS_DIR / "scope-light.svg", 150 * 1024),
]

FORBIDDEN_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("<script>", re.compile(r"<script\b", re.IGNORECASE)),
    ("<foreignObject>", re.compile(r"<foreignObject\b", re.IGNORECASE)),
    ("<image>", re.compile(r"<image\b", re.IGNORECASE)),
    ("<iframe>", re.compile(r"<iframe\b", re.IGNORECASE)),
    ("<canvas>", re.compile(r"<canvas\b", re.IGNORECASE)),
    ("<video>", re.compile(r"<video\b", re.IGNORECASE)),
    ("@import", re.compile(r"@import\b", re.IGNORECASE)),
    ("@keyframes", re.compile(r"@keyframes\b", re.IGNORECASE)),
    ("external/data href", re.compile(r'(?:xlink:)?href\s*=\s*["\']\s*(?:https?:|data:)', re.IGNORECASE)),
    ("leftover [EDIT]", re.compile(r"\[EDIT", re.IGNORECASE)),
]


def validate_svg(path: Path, max_bytes: int) -> list[str]:
    errors: list[str] = []
    if not path.exists():
        return [f"Missing file: {path}"]

    size = path.stat().st_size
    if size >= max_bytes:
        errors.append(f"Size {size} bytes exceeds limit {max_bytes} bytes")

    content = path.read_text(encoding="utf-8")
    for label, pat in FORBIDDEN_PATTERNS:
        if pat.search(content):
            errors.append(f"Forbidden pattern found: {label}")

    for fs in FONT_SIZE_RE.findall(content):
        if float(fs) < 11.0:
            errors.append(f"Font size {fs}px is below 11px minimum")
            break

    if path.name in ("dark.svg", "light.svg"):
        profile = load_profile()
        for proto in profile.get("protocols", []):
            if f">{proto.upper()}<" not in content:
                errors.append(f"Missing protocol tag: {proto.upper()}")

    if path.name in ("scope-dark.svg", "scope-light.svg"):
        live_path = DATA_DIR / "contrib.json"
        src_path = live_path if live_path.exists() else (DATA_DIR / "sample-contrib.json")
        contrib = json.loads(src_path.read_text(encoding="utf-8"))
        is_sample = bool(contrib.get("is_sample", not live_path.exists()))
        weeks = contrib.get("weeks", [])[-52:]
        weekly_totals = [sum(int(d.get("count", 0)) for d in w.get("days", [])) for w in weeks]
        calc_total = sum(weekly_totals)
        expected_total = int(contrib.get("total", calc_total))
        expected_peak = max(weekly_totals) if weekly_totals else 0
        longest = cur = 0
        for w in weeks:
            for d in w.get("days", []):
                if int(d.get("count", 0)) > 0:
                    cur += 1
                    longest = max(longest, cur)
                else:
                    cur = 0
        if f">{expected_total}<" not in content or f">{expected_peak}<" not in content or f">{longest}d<" not in content:
            errors.append(f"Scope readout mismatch (expected total={expected_total}, peak={expected_peak}, streak={longest}d)")
        if is_sample and "SAMPLE DATA" not in content:
            errors.append("Missing SAMPLE DATA stamp for sample data")
        if not is_sample and "SAMPLE DATA" in content:
            errors.append("SAMPLE DATA stamp must be removed for real contrib.json")

    try:
        root = ET.fromstring(content)
    except ET.ParseError as exc:
        errors.append(f"Invalid XML: {exc}")
        return errors

    if root.attrib.get("role") != "img":
        errors.append("Missing or invalid role='img'")
    if not root.attrib.get("aria-label", "").strip():
        errors.append("Missing aria-label attribute")

    ns = "{http://www.w3.org/2000/svg}"
    title_el = root.find(f"{ns}title")
    if title_el is None:
        title_el = root.find("title")
    if title_el is None or not (title_el.text or "").strip():
        errors.append("Missing or empty <title> element")

    return errors


def main() -> int:
    any_fail = False
    print(f"{'File':<35} {'Size (B)':>10}  {'Status'}")
    print("-" * 65)

    for path, limit in SVG_TARGETS:
        errs = validate_svg(path, limit)
        rel = path.relative_to(ROOT_DIR).as_posix()
        size = path.stat().st_size if path.exists() else 0
        if errs:
            any_fail = True
            print(f"{rel:<35} {size:>10}  FAIL: {'; '.join(errs)}")
        else:
            print(f"{rel:<35} {size:>10}  PASS")

    readme = ROOT_DIR / "README.md"
    if not readme.exists():
        any_fail = True
        print(f"{'README.md':<35} {'0':>10}  FAIL: Missing README.md")
    else:
        r_text = readme.read_text(encoding="utf-8")
        if "[EDIT" in r_text.upper():
            any_fail = True
            print(f"{'README.md':<35} {readme.stat().st_size:>10}  FAIL: Leftover [EDIT]")
        else:
            print(f"{'README.md':<35} {readme.stat().st_size:>10}  PASS")

    return 1 if any_fail else 0


if __name__ == "__main__":
    raise SystemExit(main())
