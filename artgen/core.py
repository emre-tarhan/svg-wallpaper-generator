"""
Core rendering utilities — SVG construction, color, and PNG rasterization.

Everything here is pure standard-library Python. No numpy, no Pillow.
"""

from __future__ import annotations

import os
import shutil
import subprocess


# ── Color ────────────────────────────────────────────────────

def hsl(h: float, s: float, l: float) -> str:
    """Format an HSL color as a CSS string."""
    return f"hsl({h:.0f},{s:.0f}%,{l:.0f}%)"


def hsla(h: float, s: float, l: float, a: float) -> str:
    """HSL with alpha."""
    return f"hsla({h:.0f},{s:.0f}%,{l:.0f}%,{a:.2f})"


# ── SVG primitives ───────────────────────────────────────────

def svg_open(w: int, h: int, bg: str | None = None) -> str:
    """Open an SVG document, optionally with a background rect."""
    bg_rect = f'<rect width="{w}" height="{h}" fill="{bg}"/>' if bg else ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" '
        f'width="{w}" height="{h}" viewBox="0 0 {w} {h}">{bg_rect}'
    )


def svg_close() -> str:
    """Close an SVG document."""
    return "</svg>"


def svg_gradient(grad_id: str, stops: list[tuple[float, str]],
                 x1: str = "0", y1: str = "0", x2: str = "0", y2: str = "1") -> str:
    """Build a linear gradient definition."""
    stop_tags = "".join(
        f'<stop offset="{offset:.0%}" stop-color="{color}"/>'
        for offset, color in stops
    )
    return (
        f'<defs><linearGradient id="{grad_id}" '
        f'x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">{stop_tags}</linearGradient></defs>'
    )


def save_svg(content: str, path: str) -> None:
    """Write SVG content to a file, creating parent dirs as needed."""
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)


# ── PNG rasterization ────────────────────────────────────────

def detect_converter() -> tuple[str, callable] | None:
    """Return (name, fn) for the best available SVG→PNG converter."""
    if shutil.which("rsvg-convert"):
        return ("rsvg-convert", _convert_rsvg)
    if shutil.which("inkscape"):
        return ("inkscape", _convert_inkscape)
    try:
        import cairosvg  # noqa: F401
        return ("cairosvg", _convert_cairosvg)
    except ImportError:
        pass
    for exe in ("chromium", "chromium-browser", "google-chrome"):
        if shutil.which(exe):
            return (exe, _convert_chromium)
    return None


def _convert_rsvg(svg_path, png_path, w, h, exe):
    subprocess.run(
        [exe, "-w", str(w), "-h", str(h), svg_path, "-o", png_path],
        check=True, capture_output=True,
    )


def _convert_inkscape(svg_path, png_path, w, h, exe):
    subprocess.run(
        [exe, svg_path, "--export-type=png",
         f"--export-filename={png_path}",
         f"--export-width={w}", f"--export-height={h}"],
        check=True, capture_output=True,
    )


def _convert_cairosvg(svg_path, png_path, w, h, exe):
    import cairosvg
    cairosvg.svg2png(url=svg_path, write_to=png_path,
                     output_width=w, output_height=h)


def _convert_chromium(svg_path, png_path, w, h, exe):
    """Render via headless Chromium.

    Snap-confined Chromium (detected via /snap/ in the binary path) can only
    read/write inside the real user home (/home/<USER>). Files outside that
    tree are staged inside it and moved afterwards.
    """
    env = os.environ.copy()
    exe_resolved = shutil.which(exe) or exe
    is_snap = "/snap/" in exe_resolved

    if is_snap:
        real_home = "/home/" + env.get("USER", "emre")
        env["HOME"] = real_home
    else:
        real_home = env.get("HOME", os.path.expanduser("~"))

    abs_svg = os.path.abspath(svg_path)
    abs_png = os.path.abspath(png_path)

    staged_svg = None
    if not abs_svg.startswith(real_home):
        staged_svg = os.path.join(real_home, "artgen_staging.svg")
        shutil.copy2(abs_svg, staged_svg)
        render_svg = staged_svg
    else:
        render_svg = abs_svg

    staged_png = None
    if not abs_png.startswith(real_home):
        staged_png = os.path.join(real_home, "artgen_staging.png")
        screenshot_target = staged_png
    else:
        screenshot_target = abs_png

    file_url = "file://" + render_svg
    subprocess.run(
        [exe, "--headless", "--no-sandbox", "--disable-gpu",
         "--hide-scrollbars", "--force-device-scale-factor=1",
         f"--screenshot={screenshot_target}", f"--window-size={w},{h}",
         "--virtual-time-budget=500", file_url],
        env=env, check=True, capture_output=True,
    )

    if staged_png and os.path.exists(staged_png):
        os.makedirs(os.path.dirname(abs_png) or ".", exist_ok=True)
        shutil.move(staged_png, abs_png)
    if staged_svg and os.path.exists(staged_svg):
        os.remove(staged_svg)


def render_png(svg_path: str, png_path: str, w: int, h: int,
               converter=None) -> bool:
    """Convert one SVG to PNG. Returns True on success."""
    if converter is None:
        converter = detect_converter()
    if converter is None:
        print("  \u2717 No SVG\u2192PNG converter found. Install one of:")
        print("      rsvg-convert (librsvg2-bin) | inkscape | cairosvg | chromium")
        return False
    name, fn = converter
    try:
        fn(svg_path, png_path, w, h, name)
    except subprocess.CalledProcessError as e:
        print(f"  \u2717 PNG conversion failed ({name}): {e.stderr.decode()[:200]}")
        return False
    if not os.path.exists(png_path):
        print(f"  \u2717 PNG file missing after conversion: {png_path}")
        return False
    print(f"  \U0001f5bc  {png_path}")
    return True
