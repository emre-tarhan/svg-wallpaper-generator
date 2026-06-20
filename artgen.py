#!/usr/bin/env python3
"""
Procedural Art Generator — CLI entry point.

Generates wallpapers and art pieces using eight generative techniques,
with curated presets and resolution presets from preview to 4K.
Zero external dependencies — pure Python standard library.

Usage:
    python artgen.py --wallpaper --gallery --png    # 2K gallery + PNG wallpapers
    python artgen.py --res 4k --gallery --seed 42    # 4K reproducible gallery
    python artgen.py --technique circles --png       # single technique
    python artgen.py --list                          # list all techniques

See --help for all options.
"""

import argparse
import os
import random
from datetime import datetime

from artgen import (
    REGISTRY, PRESETS, get_technique, list_techniques,
    detect_converter, render_png, save_svg, build_gallery,
)


RESOLUTIONS = {
    "preview": (800, 600),
    "square": (1000, 1000),
    "1080p": (1920, 1080),
    "2k": (2560, 1440),
    "4k": (3840, 2160),
}

ALL_TECHNIQUES = [
    "truchet", "flowfield", "landscape", "mandala",
    "circles", "waves", "lsystem", "mondrian",
]


def slugify(name):
    """Turn a preset name into a filename-safe slug."""
    return (name.lower()
             .replace(" ", "_")
             .replace("&", "ve")
             .replace("ı", "i").replace("ğ", "g").replace("ü", "u")
             .replace("ş", "s").replace("ö", "o").replace("ç", "c"))


def generate_gallery(techniques, seed, outdir, w, h, png=False):
    """Render a curated gallery and build the exhibition page."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    galdir = os.path.join(outdir, f"gallery_{timestamp}")
    os.makedirs(galdir, exist_ok=True)

    converter = detect_converter() if png else None
    if png and converter is None:
        print("  \u26a0  --png requested but no SVG\u2192PNG converter found; skipping PNG.")
        png = False
    elif png:
        print(f"  PNG converter: {converter[0]}\n")

    pieces = []
    total = 0
    for tech_slug in techniques:
        tech_cls = get_technique(tech_slug)
        if tech_cls is None:
            print(f"  \u2717 Unknown technique: {tech_slug}")
            continue
        presets = PRESETS.get(tech_slug, [{}])
        for i, preset in enumerate(presets):
            p = preset.copy()
            preset_name = p.pop("name", "default")
            sub_seed = hash((seed, tech_slug, i)) % 999999
            print(f"  \u25b8 {tech_cls.name} \u2014 {preset_name} ...")
            tech = tech_cls(w, h, seed=sub_seed, **p)
            svg = tech.render()
            stem = f"{tech_slug}_{i + 1}_{slugify(preset_name)}"
            svg_path = os.path.join(galdir, f"{stem}.svg")
            save_svg(svg, svg_path)
            if png:
                render_png(svg_path, os.path.join(galdir, f"{stem}.png"), w, h, converter)
            pieces.append({
                "slug": tech_slug,
                "name": tech_cls.name,
                "preset": preset_name,
                "stem": stem,
            })
            total += 1

    gallery_path = build_gallery(pieces, galdir, seed, w, h)
    print(f"\n\u2705 {total} pieces rendered to: {galdir}/")
    print(f"   Gallery: {gallery_path}")
    return galdir


def generate_collection(seed, outdir, w, h, png=False):
    """Render one piece per technique (random params)."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    coldir = os.path.join(outdir, f"collection_{timestamp}")
    os.makedirs(coldir, exist_ok=True)

    converter = detect_converter() if png else None
    if png and converter is None:
        print("  \u26a0  --png requested but no SVG\u2192PNG converter found; skipping PNG.")
        png = False
    elif png:
        print(f"  PNG converter: {converter[0]}\n")

    for slug in ALL_TECHNIQUES:
        tech_cls = get_technique(slug)
        if tech_cls is None:
            continue
        sub_seed = hash((seed, slug)) % 999999
        print(f"  \u25b8 {tech_cls.name} ...")
        tech = tech_cls(w, h, seed=sub_seed)
        svg = tech.render()
        path = os.path.join(coldir, f"{slug}.svg")
        save_svg(svg, path)
        if png:
            render_png(path, path.replace(".svg", ".png"), w, h, converter)

    print(f"\n\u2705 {len(ALL_TECHNIQUES)} pieces in: {coldir}/")


def generate_single(tech_slug, seed, outdir, w, h, png=False, preset_idx=None):
    """Render a single technique with a specific or random preset."""
    tech_cls = get_technique(tech_slug)
    if tech_cls is None:
        print(f"\u2717 Unknown technique: {tech_slug}")
        print(f"   Available: {', '.join(list_techniques())}")
        return

    presets = PRESETS.get(tech_slug, [{}])
    if preset_idx is not None and 0 <= preset_idx < len(presets):
        p = presets[preset_idx].copy()
        preset_name = p.pop("name", "default")
    else:
        p = {}
        preset_name = "random"

    os.makedirs(outdir, exist_ok=True)
    converter = detect_converter() if png else None

    print(f"  \u25b8 {tech_cls.name} \u2014 {preset_name} ...")
    tech = tech_cls(w, h, seed=seed, **p)
    svg = tech.render()
    stem = f"{tech_slug}_{slugify(preset_name)}"
    svg_path = os.path.join(outdir, f"{stem}.svg")
    save_svg(svg, svg_path)
    if png:
        render_png(svg_path, svg_path.replace(".svg", ".png"), w, h, converter)
    print(f"\n\u2705 {svg_path}")


def print_techniques():
    """List all registered techniques and their presets."""
    print(f"\n  {'Technique':<25s} {'Slug':<12s} {'Presets'}")
    print(f"  {'-' * 25} {'-' * 12} {'-' * 7}")
    for slug in list_techniques():
        tech = get_technique(slug)
        presets = PRESETS.get(slug, [])
        preset_names = ", ".join(p["name"] for p in presets)
        print(f"  {tech.name:<25s} {slug:<12s} {len(presets)}")
        if preset_names:
            print(f"  {'':25s} {'':12s} \u2192 {preset_names}")
    print()


def main():
    parser = argparse.ArgumentParser(
        description="Procedural art generator (SVG + PNG, no dependencies).",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="Examples:\n"
               "  python artgen.py --wallpaper --gallery --png      # 2K gallery + PNG\n"
               "  python artgen.py --res 4k --gallery --seed 42      # 4K reproducible\n"
               "  python artgen.py --technique circles --png         # single technique\n"
               "  python artgen.py --list                            # list techniques\n",
    )
    parser.add_argument("--seed", type=int, default=None, help="random seed for reproducible output")
    parser.add_argument("--gallery", action="store_true", help="render curated preset gallery (all techniques)")
    parser.add_argument("--all", action="store_true", help="render one piece per technique (random params)")
    parser.add_argument("--technique", type=str, default=None, help="render a single technique by slug")
    parser.add_argument("--list", action="store_true", help="list all techniques and presets, then exit")
    res_choices = list(RESOLUTIONS.keys())
    parser.add_argument("--res", choices=res_choices, default="preview",
                        help=f"output resolution ({', '.join(res_choices)}); default: preview")
    parser.add_argument("--wallpaper", action="store_true", help="shortcut for --res 2k (2560\u00d71440)")
    parser.add_argument("--png", action="store_true", help="also export PNG (auto-detects converter)")
    parser.add_argument("--out", default="output", help="output directory (default: output)")
    args = parser.parse_args()

    if args.list:
        print_techniques()
        return

    # Resolve resolution
    res_key = "2k" if args.wallpaper else args.res
    if args.wallpaper and args.res != "preview":
        res_key = args.res
    w, h = RESOLUTIONS[res_key]

    seed = args.seed if args.seed is not None else random.randint(0, 999999)

    print("\U0001f3a8 Procedural Art Generator")
    print(f"   Resolution: {res_key} ({w}\u00d7{h})")
    print(f"   Seed: {seed}")
    print(f"   Output: {args.out}/\n")

    if args.technique:
        generate_single(args.technique, seed, args.out, w, h, png=args.png)
    elif args.gallery:
        generate_gallery(ALL_TECHNIQUES, seed, args.out, w, h, png=args.png)
    else:
        generate_collection(seed, args.out, w, h, png=args.png)


if __name__ == "__main__":
    main()
