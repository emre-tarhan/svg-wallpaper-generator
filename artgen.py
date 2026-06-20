#!/usr/bin/env python3
"""
Procedural Art Generator — dependency-free SVG output.

Generates wallpapers and art pieces using four techniques:
  - Truchet tiles   : geometric mosaics from randomized arc tiles
  - Flow field      : organic particle streams over a trig-based noise field
  - Landscape       : fractal mountains + gradient sunset skies
  - Mandala         : radial-symmetry decorative patterns

No external dependencies — only the Python standard library. Output is
vector SVG, so images stay crisp at any zoom level and any resolution.

Usage:
    python artgen.py                          # random collection (preview)
    python artgen.py --seed 42                # reproducible output
    python artgen.py --gallery                # curated preset gallery
    python artgen.py --wallpaper              # 2K (2560x1440) wallpapers
    python artgen.py --res 4k --gallery       # 4K curated gallery
    python artgen.py --res 2k --seed 7 --gallery

See --help for all options.
"""

import math
import random
import os
import shutil
import subprocess
import argparse
from datetime import datetime


# ──────────────────────────────────────────────────────────────
# Resolution presets
# ──────────────────────────────────────────────────────────────

RESOLUTIONS = {
    "preview": (800, 600),    # fast iteration / previews
    "square":  (1000, 1000),  # square (instagram-style)
    "1080p":   (1920, 1080),  # Full HD wallpaper
    "2k":      (2560, 1440),  # QHD wallpaper (default for --wallpaper)
    "4k":      (3840, 2160),  # 4K UHD wallpaper
}


# ──────────────────────────────────────────────────────────────
# Helpers
# ──────────────────────────────────────────────────────────────

def hsl(h, s, l):
    """Format an HSL color as a CSS string."""
    return f"hsl({h:.0f},{s:.0f}%,{l:.0f}%)"


def svg_open(w, h, bg=None):
    """Open an SVG document, optionally with a background rect."""
    bg_rect = f'<rect width="{w}" height="{h}" fill="{bg}"/>' if bg else ""
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{bg_rect}'


def svg_close():
    """Close an SVG document."""
    return "</svg>"


def save_svg(content, path):
    """Write SVG content to a file, creating parent dirs as needed."""
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"  ✓ {path}")


# ──────────────────────────────────────────────────────────────
# PNG rasterization — auto-detects an available converter
# (rsvg-convert → inkscape → cairosvg → chromium headless)
# ──────────────────────────────────────────────────────────────

def detect_converter():
    """Return (name, fn) for the best available SVG→PNG converter, or None."""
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
    subprocess.run([exe, "-w", str(w), "-h", str(h), svg_path, "-o", png_path],
                   check=True, capture_output=True)


def _convert_inkscape(svg_path, png_path, w, h, exe):
    subprocess.run([exe, svg_path, "--export-type=png",
                    f"--export-filename={png_path}",
                    f"--export-width={w}", f"--export-height={h}"],
                   check=True, capture_output=True)


def _convert_cairosvg(svg_path, png_path, w, h, exe):
    import cairosvg
    cairosvg.svg2png(url=svg_path, write_to=png_path,
                     output_width=w, output_height=h)


def _convert_chromium(svg_path, png_path, w, h, exe):
    """Render via headless Chromium.

    Snap-confined Chromium (detected via /snap/ in the binary path) can only
    read/write inside the real user home (/home/<USER>), not arbitrary paths.
    If either the input SVG or output PNG is outside that directory, we stage
    the files inside it and move the result afterwards.
    """
    env = os.environ.copy()

    # Detect snap chromium by binary path, not env vars (SNAP_* aren't set
    # in the parent process, only inside the snap itself)
    exe_resolved = shutil.which(exe) or exe
    is_snap = "/snap/" in exe_resolved

    if is_snap:
        real_home = "/home/" + env.get("USER", "emre")
        env["HOME"] = real_home
    else:
        real_home = env.get("HOME", os.path.expanduser("~"))

    abs_svg = os.path.abspath(svg_path)
    abs_png = os.path.abspath(png_path)

    # Stage SVG inside real_home if snap can't reach it
    staged_svg = None
    if not abs_svg.startswith(real_home):
        staged_svg = os.path.join(real_home, "artgen_staging.svg")
        shutil.copy2(abs_svg, staged_svg)
        render_svg = staged_svg
    else:
        render_svg = abs_svg

    # Stage PNG target inside real_home if snap can't reach it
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

    # Move staged PNG to the real target
    if staged_png and os.path.exists(staged_png):
        os.makedirs(os.path.dirname(abs_png) or ".", exist_ok=True)
        shutil.move(staged_png, abs_png)

    # Clean up staged SVG
    if staged_svg and os.path.exists(staged_svg):
        os.remove(staged_svg)


def render_png(svg_path, png_path, w, h, converter=None):
    """Convert one SVG to PNG. Returns True on success."""
    if converter is None:
        converter = detect_converter()
    if converter is None:
        print("  ✗ No SVG→PNG converter found. Install one of:")
        print("      rsvg-convert (librsvg2-bin / librsvg)  — recommended")
        print("      inkscape  |  cairosvg (pip)  |  chromium")
        return False
    name, fn = converter
    try:
        fn(svg_path, png_path, w, h, name)
    except subprocess.CalledProcessError as e:
        print(f"  ✗ PNG conversion failed ({name}): {e.stderr.decode()[:200]}")
        return False
    # Verify the file was actually created (snap chromium can silently drop writes)
    if not os.path.exists(png_path):
        print(f"  ✗ PNG conversion reported success but file is missing: {png_path}")
        if name in ("chromium", "chromium-browser", "google-chrome"):
            print("      This is a known snap Chromium limitation — "
                  "try writing to a directory under your home folder.")
        return False
    print(f"  🖼  {png_path}")
    return True


def slugify(name):
    """Turn a preset name into a filename-safe slug."""
    return (name.lower()
             .replace(" ", "_")
             .replace("&", "ve")
             .replace("ı", "i").replace("ğ", "g").replace("ü", "u")
             .replace("ş", "s").replace("ö", "o").replace("ç", "c"))


# ──────────────────────────────────────────────────────────────
# 1. TRUCHET TILES — Geometric mosaic
#    Each cell holds two quarter-arcs in one of two orientations.
#    Neighboring cells join into flowing tunnels and loops.
# ──────────────────────────────────────────────────────────────

def generate_truchet(w, h, seed=None, *, cell=50, hue_base=220, hue_range=40,
                     sat=70, light=60, stroke_w=5, accent_ratio=0.15, **_):
    rng = random.Random(seed)
    r = cell / 2
    bg = hsl(hue_base, 25, 8)
    fg = hsl(hue_base, sat, light)
    accent = hsl((hue_base + hue_range) % 360, 80, 60)

    cols, rows = w // cell, h // cell
    parts = [svg_open(w, h, bg)]

    for row in range(rows):
        for col in range(cols):
            x, y = col * cell, row * cell
            color = accent if rng.random() < accent_ratio else fg
            if rng.choice([0, 1]) == 0:
                parts.append(f'<path d="M{x},{y+r} A{r},{r} 0 0 1 {x+r},{y}" stroke="{color}" stroke-width="{stroke_w}" fill="none"/>')
                parts.append(f'<path d="M{x+r},{y+cell} A{r},{r} 0 0 1 {x+cell},{y+r}" stroke="{color}" stroke-width="{stroke_w}" fill="none"/>')
            else:
                parts.append(f'<path d="M{x+r},{y} A{r},{r} 0 0 1 {x+cell},{y+r}" stroke="{color}" stroke-width="{stroke_w}" fill="none"/>')
                parts.append(f'<path d="M{x},{y+r} A{r},{r} 0 0 1 {x+r},{y+cell}" stroke="{color}" stroke-width="{stroke_w}" fill="none"/>')

    parts.append(svg_close())
    return "".join(parts)


# ──────────────────────────────────────────────────────────────
# 2. FLOW FIELD — Particle streams
#    Particles drift through a trig-based pseudo-noise field.
#    Overlapping trails build up an organic, fluid texture.
# ──────────────────────────────────────────────────────────────

def generate_flowfield(w, h, seed=None, *, hue_base=25, sat_range=(55, 85),
                       light_range=(45, 75), density=1800, angle_mult=3.0,
                       noise_scale=0.005, **_):
    rng = random.Random(seed)
    s_lo, s_hi = sat_range
    l_lo, l_hi = light_range
    # Resolution-relative scaling: keep visual density consistent across sizes.
    scale = min(w, h) / 700.0
    area_ratio = (w * h) / (1000.0 * 700.0)
    n_particles = int(density * area_ratio)
    step = 4.5 * scale
    stroke_base = 0.9 * scale
    max_steps = 80

    bg = hsl(hue_base, 30, 6)
    parts = [svg_open(w, h, bg)]

    for _ in range(n_particles):
        x, y = rng.uniform(0, w), rng.uniform(0, h)
        color = hsl((hue_base + rng.randint(-30, 30)) % 360,
                    rng.randint(s_lo, s_hi), rng.randint(l_lo, l_hi))
        opacity = rng.uniform(0.15, 0.5)
        sw = rng.uniform(0.4, 1.5) * scale
        pts = []
        for _ in range(max_steps):
            if not (0 <= x <= w and 0 <= y <= h):
                break
            angle = (math.sin(x * noise_scale) * math.cos(y * noise_scale * 1.3)
                     + math.sin((x + y) * noise_scale * 0.7)) * math.pi * angle_mult
            x += math.cos(angle) * step
            y += math.sin(angle) * step
            pts.append((x, y))
        if len(pts) > 2:
            d = "M" + " L".join(f"{px:.1f},{py:.1f}" for px, py in pts)
            parts.append(
                f'<path d="{d}" stroke="{color}" stroke-width="{sw:.2f}" '
                f'fill="none" opacity="{opacity:.2f}" stroke-linecap="round"/>'
            )

    parts.append(svg_close())
    return "".join(parts)


# ──────────────────────────────────────────────────────────────
# 3. LANDSCAPE — Fractal mountains + sunset
#    Multi-layer terrain via midpoint displacement, gradient sky, sun.
# ──────────────────────────────────────────────────────────────

def midpoint_displace(points, roughness, rng, depth=6):
    """Fractalize a polyline via midpoint displacement."""
    for _ in range(depth):
        new_points = []
        for i in range(len(points) - 1):
            mx = (points[i][0] + points[i + 1][0]) / 2
            my = (points[i][1] + points[i + 1][1]) / 2 + rng.uniform(-roughness, roughness)
            new_points.append(points[i])
            new_points.append((mx, my))
        new_points.append(points[-1])
        points = new_points
        roughness *= 0.55
    return points


def generate_landscape(w, h, seed=None, *, sky_warm=10, sky_cool=260,
                       sun_hue=30, n_layers=4, **_):
    rng = random.Random(seed)
    scale = min(w, h) / 700.0
    parts = [svg_open(w, h)]

    # Sky gradient
    parts.append(
        '<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{hsl(sky_cool, 60, 20)}"/>'
        f'<stop offset="40%" stop-color="{hsl(sky_warm, 75, 45)}"/>'
        f'<stop offset="70%" stop-color="{hsl((sky_warm + 20) % 360, 85, 60)}"/>'
        f'<stop offset="100%" stop-color="{hsl((sky_warm + 40) % 360, 70, 70)}"/>'
        '</linearGradient></defs>'
    )
    parts.append(f'<rect width="{w}" height="{h}" fill="url(#sky)"/>')

    # Sun + halo (scaled to canvas height)
    sun_x = rng.uniform(w * 0.25, w * 0.75)
    sun_y = h * rng.uniform(0.35, 0.5)
    sun_r = h * rng.uniform(0.055, 0.11)
    sun_color = hsl(sun_hue, rng.randint(80, 100), rng.randint(65, 80))
    parts.append(f'<circle cx="{sun_x:.0f}" cy="{sun_y:.0f}" r="{sun_r:.0f}" fill="{sun_color}" opacity="0.9"/>')
    parts.append(f'<circle cx="{sun_x:.0f}" cy="{sun_y:.0f}" r="{sun_r * 1.6:.0f}" fill="{sun_color}" opacity="0.2"/>')

    # Mountain layers (back to front)
    for layer in range(n_layers):
        base_y = h * (0.45 + layer * 0.12)
        roughness = h * (0.15 - layer * 0.02)
        pts = midpoint_displace([(0, base_y), (w, base_y)], roughness, rng)
        poly = " ".join(f"{px:.0f},{py:.0f}" for px, py in pts)
        poly += f" {w:.0f},{h} 0,{h}"
        shade = 15 + layer * 12
        parts.append(f'<polygon points="{poly}" fill="{hsl(sky_cool, rng.randint(20, 45), shade)}"/>')

    parts.append(svg_close())
    return "".join(parts)


# ──────────────────────────────────────────────────────────────
# 4. MANDALA — Radial symmetry
#    One "slice" is designed, then rotated N times around the center.
# ──────────────────────────────────────────────────────────────

_MANDALA_RENDER = {
    "circle":   lambda e, cx, cy, t: f'<circle cx="{e[1]}" cy="{e[2]}" r="{e[3]:.1f}" fill="{e[4]}" opacity="{e[5]:.2f}" {t}/>',
    "ellipse":  lambda e, cx, cy, t: f'<ellipse cx="{e[1]}" cy="{e[2]}" rx="{e[3]:.1f}" ry="{e[4]:.1f}" fill="{e[5]}" opacity="{e[6]:.2f}" {t}/>',
    "line":     lambda e, cx, cy, t: f'<line x1="{cx}" y1="{cy}" x2="{e[1]}" y2="{e[2]}" stroke="{e[4]}" stroke-width="2" opacity="{e[5]:.2f}" {t}/>',
    "triangle": lambda e, cx, cy, t: (lambda ex, ey, sz: f'<polygon points="{ex},{ey-sz:.1f} {ex-sz:.1f},{ey+sz:.1f} {ex+sz:.1f},{ey+sz:.1f}" fill="{e[4]}" opacity="{e[5]:.2f}" {t}/>')(e[1], e[2], e[3]),
}


def generate_mandala(w, h, seed=None, *, n_slices=None, hue_base=None, **_):
    rng = random.Random(seed)
    cx, cy = w / 2, h / 2
    max_r = min(w, h) * 0.45
    scale = min(w, h) / 700.0
    n_slices = n_slices or rng.choice([6, 8, 10, 12, 16])
    hue_base = hue_base if hue_base is not None else rng.randint(0, 360)

    bg = hsl(hue_base, 20, 5)
    parts = [svg_open(w, h, bg)]

    # Build one wedge's elements
    elements = []
    n_rings = rng.randint(4, 8)
    for ring in range(1, n_rings + 1):
        r = (ring / n_rings) * max_r
        shape = rng.choice(["circle", "ellipse", "line", "triangle"])
        size = rng.uniform(8, 30) * (1 + ring * 0.1) * scale
        hue = (hue_base + ring * rng.randint(10, 40)) % 360
        color = hsl(hue, rng.randint(60, 90), rng.randint(45, 70))
        op = rng.uniform(0.6, 0.95)
        if shape == "circle":
            elements.append(("circle", cx, cy - r, size, color, op))
        elif shape == "ellipse":
            elements.append(("ellipse", cx, cy - r, size, size * 2, color, op))
        elif shape == "line":
            elements.append(("line", cx, cy - r + size, None, color, op))
        else:
            elements.append(("triangle", cx, cy - r, size, color, op))

    # Rotate the wedge around the center
    angle_step = 360.0 / n_slices
    for i in range(n_slices):
        transform = f'transform="rotate({i * angle_step:.1f},{cx},{cy})"'
        for elem in elements:
            renderer = _MANDALA_RENDER[elem[0]]
            parts.append(renderer(elem, cx, cy, transform))

    # Center ornament
    center_r = rng.uniform(10, 25) * scale
    center_color = hsl((hue_base + 180) % 360, 80, 60)
    parts.append(f'<circle cx="{cx}" cy="{cy}" r="{center_r:.0f}" fill="{center_color}"/>')
    parts.append(f'<circle cx="{cx}" cy="{cy}" r="{center_r * 1.8:.0f}" fill="{center_color}" opacity="0.3"/>')

    parts.append(svg_close())
    return "".join(parts)


# ──────────────────────────────────────────────────────────────
# Registry + curated presets
# ──────────────────────────────────────────────────────────────

TECHNIQUES = {
    "truchet":   ("Truchet Mosaic",       generate_truchet),
    "flowfield": ("Flow Field",           generate_flowfield),
    "landscape": ("Procedural Landscape", generate_landscape),
    "mandala":   ("Mandala",              generate_mandala),
}

GALLERY_PRESETS = {
    "truchet": [
        {"name": "Navy & Gold",    "hue_base": 220, "hue_range": 40, "sat": 70, "light": 60, "cell": 50, "stroke_w": 5, "accent_ratio": 0.15},
        {"name": "Graphite Minimal", "hue_base": 0, "hue_range": 0,  "sat": 5,  "light": 70, "cell": 60, "stroke_w": 3, "accent_ratio": 0.30},
        {"name": "Turquoise Flow", "hue_base": 170, "hue_range": 60, "sat": 80, "light": 55, "cell": 40, "stroke_w": 6, "accent_ratio": 0.20},
    ],
    "flowfield": [
        {"name": "Sunrise",    "hue_base": 25,  "sat_range": (55, 85), "light_range": (45, 75), "density": 1800, "angle_mult": 3.0, "noise_scale": 0.005},
        {"name": "Deep Sea",   "hue_base": 190, "sat_range": (50, 80), "light_range": (30, 60), "density": 2000, "angle_mult": 2.5, "noise_scale": 0.004},
        {"name": "Purple Mist", "hue_base": 280, "sat_range": (40, 70), "light_range": (50, 80), "density": 1500, "angle_mult": 4.0, "noise_scale": 0.006},
    ],
    "landscape": [
        {"name": "Crimson Dusk",  "sky_warm": 10,  "sky_cool": 260, "sun_hue": 30, "n_layers": 4},
        {"name": "Polar Night",   "sky_warm": 200, "sky_cool": 220, "sun_hue": 50, "n_layers": 5},
        {"name": "Desert Mirage", "sky_warm": 35,  "sky_cool": 300, "sun_hue": 45, "n_layers": 3},
    ],
    "mandala": [
        {"name": "Saffron",   "hue_base": 35},
        {"name": "Indigo",    "hue_base": 240},
        {"name": "Emerald",   "hue_base": 150},
    ],
}

DEFAULT_GALLERY_TECHNIQUES = ["truchet", "flowfield", "landscape"]


# ──────────────────────────────────────────────────────────────
# Orchestration
# ──────────────────────────────────────────────────────────────

def generate_gallery(techniques, seed, outdir, w, h, png=False):
    """Render a curated gallery: each technique's presets at the given size."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    galdir = os.path.join(outdir, f"gallery_{timestamp}")
    os.makedirs(galdir, exist_ok=True)

    converter = detect_converter() if png else None
    if png and converter is None:
        print("  ⚠  --png requested but no SVG→PNG converter found; skipping PNG.")
        png = False
    elif png:
        print(f"  PNG converter: {converter[0]}\n")

    rendered = []
    for tech in techniques:
        display_name = TECHNIQUES[tech][0]
        for i, preset in enumerate(GALLERY_PRESETS[tech]):
            sub_seed = hash((seed, tech, i)) % 999999
            print(f"  ▸ {display_name} — {preset['name']} ...")
            svg = TECHNIQUES[tech][1](w, h, seed=sub_seed, **preset)
            fname = f"{tech}_{i + 1}_{slugify(preset['name'])}.svg"
            path = os.path.join(galdir, fname)
            save_svg(svg, path)
            if png:
                png_fname = fname.replace(".svg", ".png")
                render_png(path, os.path.join(galdir, png_fname), w, h, converter)
            rendered.append((tech, preset["name"], fname, os.path.getsize(path)))

    _write_gallery_index(galdir, rendered, seed, w, h)
    print(f"\n✅ {len(rendered)} pieces in: {galdir}/")
    print(f"   Open {galdir}/index.html to browse.")
    return galdir


def generate_collection(seed, outdir, w, h, png=False):
    """Render one piece per technique at the given size."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    coldir = os.path.join(outdir, f"collection_{timestamp}")
    os.makedirs(coldir, exist_ok=True)

    converter = detect_converter() if png else None
    if png and converter is None:
        print("  ⚠  --png requested but no SVG→PNG converter found; skipping PNG.")
        png = False
    elif png:
        print(f"  PNG converter: {converter[0]}\n")

    for key, (display_name, func) in TECHNIQUES.items():
        sub_seed = hash((seed, key)) % 999999
        print(f"  ▸ {display_name} ...")
        svg = func(w, h, seed=sub_seed)
        path = os.path.join(coldir, f"{key}.svg")
        save_svg(svg, path)
        if png:
            render_png(path, path.replace(".svg", ".png"), w, h, converter)

    print(f"\n✅ {len(TECHNIQUES)} pieces in: {coldir}/")


def _write_gallery_index(galdir, rendered, seed, w, h):
    """Write an index.html that showcases all gallery pieces."""
    groups = {}
    for tech, name, fname, size in rendered:
        groups.setdefault(tech, []).append((name, fname, size))

    section_titles = {k: v[0] for k, v in TECHNIQUES.items()}
    icons = {"truchet": "🌀", "flowfield": "🌊", "landscape": "🏙️", "mandala": "🔆"}

    rows = ["""<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Procedural Art Gallery</title>
<style>
  * { margin:0; padding:0; box-sizing:border-box; }
  body { background:#0a0a0a; color:#e0e0e0;
    font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;
    min-height:100vh; padding:40px 20px; }
  h1 { text-align:center; font-size:2.2em; font-weight:300; letter-spacing:2px;
    margin-bottom:8px;
    background:linear-gradient(135deg,#667eea,#f093fb,#f5576c);
    -webkit-background-clip:text; -webkit-text-fill-color:transparent; background-clip:text; }
  .subtitle { text-align:center; color:#666; margin-bottom:50px; font-size:.9em; }
  .section { max-width:1200px; margin:0 auto 60px; }
  .section-title { font-size:1.3em; font-weight:400; margin-bottom:20px;
    padding-bottom:10px; border-bottom:1px solid #222; color:#aaa; }
  .grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(300px,1fr)); gap:24px; }
  .card { background:#111; border-radius:12px; overflow:hidden;
    border:1px solid #1a1a1a; transition:transform .3s,border-color .3s; }
  .card:hover { transform:translateY(-4px); border-color:#333; }
  .card img { width:100%; height:300px; object-fit:cover; display:block; }
  .card .label { padding:14px 18px; font-size:.95em; color:#ccc;
    display:flex; justify-content:space-between; align-items:center; }
  .card .size { color:#555; font-size:.8em; }
  footer { text-align:center; color:#444; margin-top:60px; font-size:.85em; }
</style></head><body>
"""]
    rows.append(f'<h1>🎨 Procedural Art Gallery</h1>')
    rows.append(f'<p class="subtitle">Seed {seed} · {w}×{h} · {len(rendered)} pieces</p>')

    for tech, items in groups.items():
        icon = icons.get(tech, "•")
        rows.append(f'<div class="section"><h2 class="section-title">{icon} {section_titles[tech]}</h2><div class="grid">')
        for name, fname, size in items:
            kb = size / 1024
            size_str = f"{kb:.0f} KB" if kb < 1024 else f"{kb / 1024:.1f} MB"
            rows.append(
                f'<div class="card"><img src="{fname}" alt="{name}"/>'
                f'<div class="label"><span>{name}</span><span class="size">{size_str}</span></div></div>'
            )
        rows.append('</div></div>')

    rows.append('<footer>Generated with <code>artgen.py --gallery</code>. '
                'All pieces are vector SVG — lossless at any zoom.</footer>'
                '</body></html>')

    with open(os.path.join(galdir, "index.html"), "w", encoding="utf-8") as f:
        f.write("\n".join(rows))


# ──────────────────────────────────────────────────────────────
# CLI
# ──────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description="Procedural art generator (SVG, no dependencies).",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="Examples:\n"
               "  python artgen.py --wallpaper --gallery --png    # 2K gallery + PNG wallpapers\n"
               "  python artgen.py --res 4k --png --seed 7        # 4K collection with PNGs\n"
               "  python artgen.py --gallery --seed 42            # reproducible SVG gallery\n",
    )
    parser.add_argument("--seed", type=int, default=None, help="random seed (reproducible output)")
    parser.add_argument("--gallery", action="store_true", help="render curated preset gallery")
    parser.add_argument("--all", action="store_true", help="render one piece per technique (collection)")
    res_choices = list(RESOLUTIONS.keys())
    parser.add_argument("--res", choices=res_choices, default="preview",
                        help=f"output resolution ({', '.join(res_choices)}); default: preview")
    parser.add_argument("--wallpaper", action="store_true", help="shortcut for --res 2k (2560x1440)")
    parser.add_argument("--out", default="output", help="output directory (default: output)")
    parser.add_argument("--png", action="store_true",
                        help="also export PNG (auto-detects rsvg-convert/inkscape/chromium)")
    args = parser.parse_args()

    # Resolve resolution
    res_key = "2k" if args.wallpaper else args.res
    w, h = RESOLUTIONS[res_key]
    if args.wallpaper and args.res != "preview":
        # --wallpaper and explicit --res both given: honor the explicit one
        res_key = args.res
        w, h = RESOLUTIONS[res_key]

    seed = args.seed if args.seed is not None else random.randint(0, 999999)

    print("🎨 Procedural Art Generator")
    print(f"   Resolution: {res_key} ({w}×{h})")
    print(f"   Seed: {seed}")
    print(f"   Output: {args.out}/\n")

    if args.gallery:
        generate_gallery(DEFAULT_GALLERY_TECHNIQUES, seed, args.out, w, h, png=args.png)
    else:
        generate_collection(seed, args.out, w, h, png=args.png)


if __name__ == "__main__":
    main()
